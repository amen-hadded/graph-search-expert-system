import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from search_engine import INFORMED, UNINFORMED, Graph, astar, rbfs, run_to_end, sba_star, ucs


def random_graph(seed):
    rng = random.Random(seed)
    graph = Graph()
    names = [f"N{i}" for i in range(8)]
    for name in names:
        graph.add_node(name, h=0)
    for u in names:
        for v in names:
            if u != v and rng.random() < 0.3:
                graph.add_edge(u, v, rng.randint(1, 9))
    graph.start, graph.goal = names[0], names[-1]
    # Heuristique admissible : la moitié du coût réel restant.
    for name, cost in graph.true_costs_to_goal().items():
        graph.set_h(name, 0 if cost == float("inf") else cost // 2)
    return graph


class SearchTest(unittest.TestCase):
    def test_every_algorithm_finds_a_valid_path(self):
        graph = Graph.example()
        for name, algorithm in {**UNINFORMED, **INFORMED}.items():
            with self.subTest(name):
                result, _, _ = run_to_end(algorithm, graph)
                self.assertTrue(result["found"])
                self.assertEqual((result["path"][0], result["path"][-1]), ("S", "G"))
                self.assertEqual(result["cost"], graph.path_cost(result["path"]))

    def test_optimal_algorithms_agree(self):
        solved = 0
        for seed in range(200):
            graph = random_graph(seed)
            best = graph.true_costs_to_goal().get(graph.start, float("inf"))
            for algorithm in (ucs, astar, sba_star, rbfs):
                with self.subTest(seed=seed, algorithm=algorithm.__name__):
                    result, _, _ = run_to_end(algorithm, graph)
                    self.assertEqual(result["found"], best != float("inf"))
                    if result["found"]:
                        self.assertEqual(result["cost"], best)
            solved += best != float("inf")
        self.assertGreater(solved, 100)


if __name__ == "__main__":
    unittest.main()
