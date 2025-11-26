# algorithms/cultural_improved.py
"""
Improved Cultural Algorithm for N-Queens Problem.
- belief values kept as floats
- weighted sampling for cultural influence
- fitness caching
- situational memory + random immigrants
"""

import random
import time
from typing import Optional, List, Callable, Dict, Tuple
from utils.helpers import count_conflicts, random_state

def fitness(state: List[int]) -> int:
    return count_conflicts(state)

def best_individual(individuals: List[Tuple[List[int], int]]) -> List[int]:
    return min(individuals, key=lambda x: x[1])

def weighted_choice_from_dict(d: Dict[int, float]) -> int:
    items = list(d.items())
    total = sum(w for _, w in items)
    if total <= 0:
        return random.choice([k for k,_ in items])
    r = random.random() * total
    upto = 0.0
    for k, w in items:
        upto += w
        if r <= upto:
            return k
    return items[-1][0]

def cultural_solve(n: int, visualize_callback: Optional[Callable] = None,
                   delay: float = 0.0, pop_size: Optional[int] = None,
                   generations: Optional[int] = None) -> Optional[List[int]]:
    if pop_size is None:
        pop_size = max(50, min(200, n * 20))
    if generations is None:
        generations = max(1000, min(10000, n * 1000))

    population = [random_state(n) for _ in range(pop_size)]
    # fitness cache: list of tuples (solution, fitness)
    fitness_cache: List[Tuple[List[int], int]] = [(ind, fitness(ind)) for ind in population]

    if visualize_callback:
        best, best_conf = best_individual(fitness_cache)
        visualize_callback(best, action=None)
        if delay:
            time.sleep(delay)

    # belief[col] : map row -> float score
    belief: List[Dict[int, float]] = [dict() for _ in range(n)]
    situational_memory: List[List[int]] = []  # store some best examples
    random_immigrant_rate = 0.05  # fraction of new population replaced by random individuals

    def update_belief_space(fitness_cache: List[Tuple[List[int], int]],
                            decay_factor: float = 0.97,
                            top_fraction: float = 0.2) -> None:
        # decay (keep floats)
        for col in range(n):
            for row in list(belief[col].keys()):
                belief[col][row] *= decay_factor
                if belief[col][row] < 1e-6:
                    del belief[col][row]

        # rank by fitness (lower is better)
        ranked = sorted(fitness_cache, key=lambda x: x[1])
        top_k = max(1, int(len(ranked) * top_fraction))
        for individual, _ in ranked[:top_k]:
            for col, row in enumerate(individual):
                belief[col][row] = belief[col].get(row, 0.0) + 1.0

        # update situational memory (keep best few unique)
        for individual, _ in ranked[:max(1, top_k)]:
            if individual not in situational_memory:
                situational_memory.append(individual.copy())
        # keep memory small
        if len(situational_memory) > 10:
            situational_memory[:] = situational_memory[:10]

    def apply_cultural_influence(individual: List[int]) -> List[int]:
        influenced = individual.copy()
        # For each column, sample a row from belief with probability proportional to belief weight,
        # else leave as-is. This preserves diversity.
        for col in range(n):
            if belief[col]:
                # compute influence probability proportional to max weight normalized
                max_w = max(belief[col].values())
                norm_prob = 0.2 + (max_w / (1 + max_w)) * 0.6  # in (0.2, 0.8)
                if random.random() < norm_prob:
                    # pick a row weighted by belief counts
                    chosen_row = weighted_choice_from_dict(belief[col])
                    influenced[col] = chosen_row
        return influenced

    def tournament_select(pop: List[Tuple[List[int], int]], k: int = 3):
        competitors = random.sample(pop, k)
        return best_individual(competitors)[0]

    update_belief_space(fitness_cache)

    previous_best = None
    for generation in range(generations):
        # get best via fitness_cache
        best, best_conf = best_individual(fitness_cache)

        if visualize_callback:
            if previous_best is None or best != previous_best:
                visualize_callback(best, action=None)
                if delay:
                    time.sleep(delay)

        # if best_conf == 0:
        #     if visualize_callback:
        #         visualize_callback(best, action="place_confirm")
        #     return best

        new_population: List[List[int]] = []
        # elitism: keep best one
        new_population.append(best.copy())

        # optionally insert one situational template occasionally
        if situational_memory and random.random() < 0.1:
            new_population.append(random.choice(situational_memory).copy())

        while len(new_population) < pop_size:
            p1 = tournament_select(fitness_cache)
            p2 = tournament_select(fitness_cache)
            point = random.randint(1, n - 1)
            child = p1[:point] + p2[point:]
            # cultural influence (probabilistic)
            child = apply_cultural_influence(child)

            # mutation with small guaranteed floor
            mutation_rate = 0.25 if best_conf > n // 2 else 0.08
            if random.random() < mutation_rate:
                col = random.randint(0, n - 1)
                child[col] = random.randint(0, n - 1)

            new_population.append(child)

        # random immigrants to keep diversity
        num_immigrants = max(1, int(pop_size * random_immigrant_rate))
        for i in range(num_immigrants):
            new_population[-1 - i] = random_state(n)

        # rebuild fitness_cache
        fitness_cache = [(ind, fitness(ind)) for ind in new_population]

        # update belief & situational memory
        update_belief_space(fitness_cache)

        population = [ind for ind, _ in fitness_cache]
        previous_best = best

    #best 4 individuals
    best_4 = sorted(fitness_cache, key=lambda x: x[1])[:4]
    
    print("Best 4:", best_4)
    if best_4[0][1] == 0:
        best_4 = [ind for ind, _ in best_4]
        if visualize_callback:
            visualize_callback(best_4, action="place_confirm")
        return best_4
    return None