from __future__ import annotations

import unittest
from pathlib import Path

from search_engine import SearchEngine, levenshtein_distance

DOCS_DIR = Path(__file__).resolve().parent / "dataset" / "docs"


class StandardTestCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = SearchEngine(DOCS_DIR)

    def test_dataset_loaded(self) -> None:
        self.assertEqual(len(self.engine.documents), 30)

    def test_search_and_ranking(self) -> None:
        cases = [
            ("dijkstra", "doc10_dijkstra_shortest_path.txt", {"doc24_routing_protocols.txt", "doc06_heaps_priority_queues.txt"}),
            ("binary search", "doc08_binary_search_algorithm.txt", {"doc04_binary_search_trees.txt", "doc09_graph_traversal_bfs_dfs.txt"}),
            ("cache memory", "doc15_cache_memory_hierarchy.txt", {"doc20_virtual_memory_paging.txt", "doc14_cpu_architecture_pipelining.txt"}),
            ("inverted index", "doc28_search_engines_inverted_index.txt", {"doc03_hash_tables.txt", "doc27_relational_databases_sql.txt"}),
            ("microcontroller", "doc13_microcontrollers_and_arduino.txt", {"doc17_fpga_and_verilog.txt"}),
        ]
        for query, expected_top1, expected_others in cases:
            with self.subTest(query=query):
                results = self.engine.search(query, limit=5)
                filenames = [r["filename"] for r in results]
                self.assertEqual(filenames[0], expected_top1, f"Got: {filenames}")
                for doc in expected_others:
                    self.assertIn(doc, filenames, f"{doc} missing from top 5 for '{query}': {filenames}")

    def test_autocomplete(self) -> None:
        cases = [
            ("alg", {"algorithms", "algorithm", "algebra"}),
            ("bin", {"binary"}),
            ("net", {"network", "networks", "networking"}),
            ("mem", {"memory", "memoization"}),
        ]
        for prefix, expected_words in cases:
            with self.subTest(prefix=prefix):
                suggestions = set(self.engine.autocomplete(prefix, limit=10))
                self.assertTrue(expected_words.issubset(suggestions), f"Got {suggestions} for '{prefix}'")

    def test_autocorrect(self) -> None:
        cases = [
            ("algoritm", "algorithm", 1),
            ("dijksta", "dijkstra", 1),
            ("binaary", "binary", 1),
            ("microcontroler", "microcontroller", 1),
            ("databse", "database", 1),
            ("compilor", "compiler", 1),
            ("netwrok", "network", 2),
        ]
        for typo, expected, expected_dist in cases:
            with self.subTest(typo=typo):
                fixed, dist = self.engine.autocorrect_word(typo)
                self.assertEqual(fixed, expected)
                self.assertEqual(dist, expected_dist)
                self.assertEqual(levenshtein_distance(typo, expected), expected_dist)


if __name__ == "__main__":
    unittest.main(verbosity=2)
