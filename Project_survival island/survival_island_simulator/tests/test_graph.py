"""Pengujian Graph adjacency list dan BFS."""

import unittest

from structures.graph import IslandGraph


class TestIslandGraph(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = IslandGraph()
        for area in ["beach", "forest", "river", "cave", "mountain", "waterfall", "island"]:
            self.graph.add_area(area)
        for area_a, area_b in [
            ("beach", "forest"),
            ("beach", "cave"),
            ("forest", "river"),
            ("forest", "mountain"),
            ("river", "waterfall"),
            ("cave", "mountain"),
            ("mountain", "waterfall"),
        ]:
            self.graph.add_path(area_a, area_b)

    def test_neighbors_direct_connection(self) -> None:
        self.assertEqual(set(self.graph.neighbors("beach")), {"forest", "cave"})

    def test_path_is_bidirectional(self) -> None:
        self.assertTrue(self.graph.is_connected("beach", "forest"))
        self.assertTrue(self.graph.is_connected("forest", "beach"))
        self.assertFalse(self.graph.is_connected("beach", "waterfall"))

    def test_bfs_order(self) -> None:
        self.assertEqual(
            self.graph.bfs("beach"),
            ["beach", "forest", "cave", "river", "mountain", "waterfall"],
        )

    def test_reachable_excludes_start(self) -> None:
        reachable = self.graph.reachable_from("beach")
        self.assertEqual(len(reachable), 5)
        self.assertNotIn("beach", reachable)
        self.assertNotIn("island", reachable)

    def test_bfs_disconnected_area_isolated(self) -> None:
        self.assertEqual(self.graph.bfs("island"), ["island"])

    def test_unknown_area_raises(self) -> None:
        with self.assertRaises(KeyError):
            self.graph.neighbors("unknown")
        with self.assertRaises(KeyError):
            self.graph.bfs("unknown")

    def test_self_path_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.graph.add_path("beach", "beach")

    def test_shortest_path(self) -> None:
        self.assertEqual(
            self.graph.shortest_path("beach", "waterfall"),
            ["beach", "forest", "river", "waterfall"],
        )
        self.assertEqual(self.graph.shortest_path("beach", "beach"), ["beach"])

    def test_shortest_path_unreachable_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.graph.shortest_path("beach", "island")

    def test_shortest_path_respects_allowed_areas(self) -> None:
        allowed = {"beach", "forest", "river", "waterfall"}
        self.assertEqual(
            self.graph.shortest_path("beach", "waterfall", allowed_areas=allowed),
            ["beach", "forest", "river", "waterfall"],
        )
        with self.assertRaises(ValueError):
            self.graph.shortest_path(
                "beach", "mountain", allowed_areas={"beach", "forest"}
            )


if __name__ == "__main__":
    unittest.main()
