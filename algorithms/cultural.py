# algorithms/cultural_improved.py
"""
Improved Cultural Algorithm for N-Queens Problem.
- belief values kept as floats
- weighted sampling for cultural influence
- fitness caching
- situational memory + random immigrants
"""

import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend to avoid threading issues
import matplotlib.pyplot as plt
import random
import time
import threading
from typing import Optional, List, Callable, Dict, Tuple
from utils.helpers import count_conflicts, random_state


def fitness(state: List[int]) -> int:
    """
    args 
        state: the solution or pord
    """
    return count_conflicts(state, diagonal_distance= True)

def best_individual(individuals: List[Tuple[List[int], int]]) -> List[int]:
    """
    args
        individuals: list of tuples ( satate, fitness )
    """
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

def generate_Population(population_size: int, state_size: int):
    return [random_state(state_size) for _ in range(population_size)]

def get_Population_Fitness( population: List[ List[int] ] ) -> List[ Tuple[ List[int], int ]]:
    return [(ind, fitness(ind)) for ind in population]

def update_belief_space(belief: List[Dict[int, float]], n: int, decay_factor: float = 0.9,) -> None:
    # decay (keep floats)
    for col in range(n):
        for row in list(belief[col].keys()):
            belief[col][row] *= decay_factor
            if belief[col][row] < 1:
                del belief[col][row]

def apply_cultural_influence(individual: List[int], belief: List[Dict[int, float]], generation: int, generations: int,
                                n: int) -> List[int]:
    # influenced = individual.copy()
    # For each column, sample a row from belief with probability proportional to belief weight,
    # else leave as-is. This preserves diversity.
    for col in range(n):
        if belief[col]:
            # compute influence probability proportional to max weight normalized
            max_w = max( list(belief[col].items()), key= lambda x:x[1] )

            influence_rate = max(0.02, 1 - (generation / generations))
            if random.random() < influence_rate:
                individual[col] = weighted_choice_from_dict(belief[col])
                # individual[col] = max_w[0]

    return individual

def tournament_select(pop: List[Tuple[List[int], int]], k: int = 3):
    competitors = random.sample(pop, k)
    return best_individual(competitors)[0]


def smart_mutation(state: List[int], n: int) -> List[int]:
    new = state[:]
    col = random.randint(0, n-1)

    # جرّب 5 قيم عشوائية وشوف أفضلهم
    candidates = []
    for _ in range(5):
        trial = new[:]
        trial[col] = random.randint(0, n-1)
        candidates.append((trial, count_conflicts(trial)))

    # اختار الأقل في الـ conflict
    best = min(candidates, key=lambda x: x[1])[0]
    return best


def cultural_solve(n: int, visualize_callback: Optional[Callable] = None,
                   delay: float = 0.0, random_immigrant_rate: int = 0.05, pop_size: Optional[int] = None,
                   generations: Optional[int] = None) -> Optional[List[int]]:

    if n < 4:
        print("at leest 4 queens")
        return None
    if pop_size is None:
        pop_size = max(50, min(200, n * 20))
    if generations is None:
        generations = max(1000, min(10000, n * 1000))

    
    population = generate_Population(pop_size, n)
    
    fitness_cache = get_Population_Fitness(population)

    if visualize_callback:
        best, best_conf = best_individual(fitness_cache)
        visualize_callback(best, action=None)
        if delay:
            time.sleep(delay)

    # fitness cache: list of tuples (solution, fitness) List[ Tuple[ List[int], int ]]

    best_history = []
    avg_history = []
    worst_history = []

    # belief[col] : map row -> float score
    belief: List[Dict[int, float]] = [dict() for _ in range(n)]
    
    update_belief_space(belief, n)

    previous_best = None
    for generation in range(1,generations+1):
        # get best via fitness_cache

        best, best_rank = best_individual(fitness_cache)

        fitness_values = [conf for (_, conf) in fitness_cache]

        best_history.append(min(fitness_values))   
        avg_history.append(sum(fitness_values) / len(fitness_values))
        worst_history.append(max(fitness_values))

        if visualize_callback:
            if previous_best is None or best != previous_best:
                visualize_callback(best, action=None)
                if delay:
                    time.sleep(delay)

        if best_rank == 0:
            visualize_callback(best, action=None)
            if delay:
                time.sleep(delay)
            
            # Save fitness plot to file
            plt.figure(figsize=(10, 6))
            plt.plot(best_history, label="Best fitness")
            plt.plot(avg_history, label="Average fitness")
            plt.plot(worst_history, label="Worst fitness")
            plt.title(f"Fitness Over Generations for n={n}")
            plt.xlabel("Generation")
            plt.ylabel("Conflicts (Lower is better)")
            plt.legend()
            plt.grid(True)
            
            # Save plot to file
            import os
            plot_path = os.path.join(os.path.dirname(__file__), "..", f"cultural_fitness_n{n}.png")
            plt.savefig(plot_path, dpi=100, bbox_inches='tight')
            plt.close()
            print(f"\nFitness plot saved to: {os.path.abspath(plot_path)}")
            
            return best

        new_population: List[List[int]] = []
        # elitism: keep best one
        new_population.append(best.copy())

        while len(new_population) < pop_size:
            mail = tournament_select(fitness_cache)
            femail = tournament_select(fitness_cache)
            point = random.randint(1, n - 1)
            child = mail[:point] + femail[point:]
            # cultural influence (probabilistic)
            child = apply_cultural_influence(child, belief, generation, generations, n)

            if child == best:
                child = smart_mutation(child, n)

            # mutation with small guaranteed floor
            if best_rank == 0:
                mutation_rate = 0.4
            else:
                mutation_rate = 0.1

            if random.random() < mutation_rate:
                child = smart_mutation(child, n)

            while child in new_population:
                child = smart_mutation(child, n)
            new_population.append(child)

        # random immigrants to keep diversity
        if best_rank == 0:
            random_immigrant_rate = 0.3   # 30% immigrants

        num_immigrants = max(1, int(pop_size * random_immigrant_rate))
        for i in range(num_immigrants):
            new_population[-1 - i] = random_state(n)

        # rebuild fitness_cache
        fitness_cache = get_Population_Fitness(new_population)

        # update belief & situational memory
        update_belief_space(belief, n)


        population = [ind for ind, _ in fitness_cache]
        previous_best = best

    #best 4 individuals
    print()
    best_4 = sorted(fitness_cache, key=lambda x: x[1])[:4]
    

    # Save fitness plot to file
    plt.figure(figsize=(10, 6))
    plt.plot(best_history, label="Best fitness")
    plt.plot(avg_history, label="Average fitness")
    plt.plot(worst_history, label="Worst fitness")
    plt.title(f"Fitness Over Generations for n={n}")
    plt.xlabel("Generation")
    plt.ylabel("Conflicts (Lower is better)")
    plt.legend()
    plt.grid(True)
    
    # Save plot to file
    import os
    plot_path = os.path.join(os.path.dirname(__file__), "..", f"cultural_fitness_n{n}.png")
    plt.savefig(plot_path, dpi=100, bbox_inches='tight')
    plt.close()
    print(f"\nFitness plot saved to: {os.path.abspath(plot_path)}")

    print("Best 4:", best_4)
    if best_4[0][1] == 0:
        best_4 = [ind for ind, _ in best_4]
        if visualize_callback:
            visualize_callback(best_4, action="place_confirm")
        return best_4
    return None