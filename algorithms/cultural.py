# algorithms/cultural.py
"""
Improved Cultural Algorithm for N-Queens Problem.
"""

import random
import time
from typing import Optional, List, Callable, Dict
from utils.helpers import count_conflicts, random_state


def cultural_solve(n: int, visualize_callback: Optional[Callable] = None,
                   delay: float = 0.0, pop_size: Optional[int] = None,
                   generations: Optional[int] = None) -> Optional[List[int]]:
    # Adaptive parameter settings
    if pop_size is None:
        pop_size = max(50, min(200, n * 20))
    if generations is None:
        generations = max(1000, min(10000, n * 1000))

    population = [random_state(n) for _ in range(pop_size)]

    if visualize_callback:
        initial_best = min(population, key=lambda s: count_conflicts(s))
        visualize_callback(initial_best, action=None)
        if delay:
            time.sleep(delay)

    # belief[col][row] = number of times row appeared in column col among the best individuals
    belief: List[Dict[int, int]] = [dict() for _ in range(n)]

    # -------------------- Update belief space --------------------
    def update_belief_space(population: List[List[int]], decay_factor: float = 0.95) -> None:
        # Gradually decrease old beliefs (decay over generations)
        for col in range(n):
            for row in list(belief[col].keys()):
                belief[col][row] = int(belief[col][row] * decay_factor)
                if belief[col][row] <= 0:
                    del belief[col][row]

        ranked = sorted(population, key=lambda s: count_conflicts(s))
        top_k = max(1, pop_size // 5)
        for individual in ranked[:top_k]:
            for col, row in enumerate(individual):
                belief[col][row] = belief[col].get(row, 0) + 2  # Slightly increase influence for strong patterns

    # -------------------- Cultural influence --------------------
    def apply_cultural_influence(individual: List[int]) -> List[int]:
        influenced = individual.copy()
        for col in range(n):
            if belief[col]:
                preferred_row = max(belief[col].items(), key=lambda kv: kv[1])[0]
                freq = max(belief[col].values())
                influence_prob = min(0.8, 0.4 + (freq / (pop_size / 3)))
                if random.random() < influence_prob:
                    influenced[col] = preferred_row
        return influenced

    # -------------------- Tournament selection --------------------
    def tournament_select():
        size = 3
        competitors = random.sample(population, size)
        return min(competitors, key=lambda s: count_conflicts(s))

    # -------------------- Start of the algorithm --------------------
    update_belief_space(population)
    previous_best = None

    for generation in range(generations):
        best = min(population, key=lambda s: count_conflicts(s))
        best_conf = count_conflicts(best)

        if visualize_callback:
            if previous_best is None or best != previous_best:
                visualize_callback(best, action=None)
                if delay:
                    time.sleep(delay)

        # Check for solution
        if best_conf == 0:
            if visualize_callback:
                visualize_callback(best, action="place_confirm")
            return best

        new_population = [best.copy()]  # Elitism – keep the best solution

        while len(new_population) < pop_size:
            p1 = tournament_select()
            p2 = tournament_select()
            point = random.randint(1, n - 1)
            child = p1[:point] + p2[point:]

            # Apply cultural influence
            child = apply_cultural_influence(child)

            # Enhanced mutation
            mutation_rate = 0.25 if best_conf > n // 2 else 0.1
            if random.random() < mutation_rate:
                col = random.randint(0, n - 1)
                child[col] = random.randint(0, n - 1)

            new_population.append(child)

        population = new_population
        update_belief_space(population)
        previous_best = best

    # Final check after all generations
    best = min(population, key=lambda s: count_conflicts(s))
    if count_conflicts(best) == 0:
        if visualize_callback:
            visualize_callback(best, action="place_confirm")
        return best
    return None
