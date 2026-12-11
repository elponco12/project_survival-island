"""Pengujian alur utama simulasi (integrasi service dan struktur data)."""

import unittest

from services.game_service import GameService
from structures.exceptions import EmptyStructureError


class TestGameFlow(unittest.TestCase):
    def setUp(self) -> None:
        self.game = GameService(player_name="Penguji")

    # ---------------------------------------------------------------- awal
    def test_initial_state(self) -> None:
        self.assertEqual(self.game.player.current_area, "beach")
        self.assertTrue(self.game.player.inventory.is_empty())
        self.assertEqual(self.game.visited_areas, {"beach"})
        self.assertEqual(self.game.history.size(), 0)

    # ------------------------------------------------------------ eksplorasi
    def test_move_to_connected_area(self) -> None:
        self.game.move("forest")
        self.assertEqual(self.game.player.current_area, "forest")
        self.assertIn("forest", self.game.visited_areas)
        self.assertEqual(
            self.game.history_display()[-1]["activity"],
            "Berpindah dari Beach ke Forest.",
        )

    def test_move_to_unconnected_area_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.game.move("waterfall")
        self.assertEqual(self.game.player.current_area, "beach")

    def test_visited_set_has_no_duplicates(self) -> None:
        self.game.move("forest")
        self.game.move("beach")
        self.game.move("forest")
        self.assertEqual(self.game.visited_areas, {"beach", "forest"})
        self.assertEqual(len(self.game.visited_display()), 2)

    def test_bfs_and_reachable_areas(self) -> None:
        order = [area.area_id for area in self.game.bfs_order()]
        self.assertEqual(
            order, ["beach", "forest", "cave", "river", "mountain", "waterfall"]
        )
        self.assertEqual(len(self.game.reachable_areas()), 5)

    # ------------------------------------------------------------ pengumpulan
    def test_collect_updates_area_and_inventory(self) -> None:
        self.game.move("forest")
        self.game.collect("kayu", 2)
        self.assertEqual(self.game.areas["forest"].available("kayu"), 3)
        self.assertEqual(self.game.player.inventory.get_quantity("kayu"), 2)
        self.assertEqual(
            self.game.history_display()[-1]["activity"],
            "Mengumpulkan 2 Kayu di Forest.",
        )

    def test_collect_more_than_available_rejected(self) -> None:
        self.game.move("forest")
        with self.assertRaises(ValueError):
            self.game.collect("kayu", 99)
        self.assertEqual(self.game.areas["forest"].available("kayu"), 5)
        self.assertTrue(self.game.player.inventory.is_empty())

    def test_collect_zero_or_negative_rejected(self) -> None:
        self.game.move("forest")
        for quantity in (0, -2):
            with self.assertRaises(ValueError):
                self.game.collect("kayu", quantity)
        self.assertEqual(self.game.player.inventory.get_quantity("kayu"), 0)

    def test_collect_exhausted_resource_rejected(self) -> None:
        self.game.move("cave")
        self.game.collect("batu", 4)
        with self.assertRaises(ValueError):
            self.game.collect("batu", 1)

    # ------------------------------------------------------------------ craft
    def test_craft_success_consumes_materials(self) -> None:
        self.game.player.add_item("kayu", 2)
        self.game.player.add_item("batu", 1)
        result = self.game.craft("kapak_sederhana")
        self.assertEqual(result["result_name"], "Kapak sederhana")
        self.assertEqual(self.game.player.inventory.get_quantity("kapak_sederhana"), 1)
        self.assertEqual(self.game.player.inventory.get_quantity("kayu"), 0)
        self.assertEqual(self.game.player.inventory.get_quantity("batu"), 0)

    def test_craft_without_materials_does_not_change_inventory(self) -> None:
        self.game.player.add_item("kayu", 2)
        with self.assertRaises(ValueError) as context:
            self.game.craft("kapak_sederhana")
        self.assertIn("Batu", str(context.exception))
        self.assertEqual(self.game.player.inventory.get_quantity("kayu"), 2)
        self.assertEqual(self.game.player.inventory.get_quantity("kapak_sederhana"), 0)

    def test_queue_fifo_processing(self) -> None:
        self.game.player.add_item("kayu", 10)
        self.game.player.add_item("serat", 10)
        self.game.player.add_item("batu", 10)

        self.game.enqueue_craft("obor")
        self.game.enqueue_craft("palu_batu")
        self.assertEqual(self.game.craft_queue.size(), 2)

        first = self.game.process_next_craft()
        self.assertEqual(first["recipe_name"], "Obor")
        second = self.game.process_next_craft()
        self.assertEqual(second["recipe_name"], "Palu batu")
        self.assertTrue(self.game.craft_queue.is_empty())
        self.assertIn("obor", self.game.crafted_items)
        self.assertIn("palu_batu", self.game.crafted_items)

    def test_queue_empty_processing_raises_controlled_error(self) -> None:
        with self.assertRaises(EmptyStructureError):
            self.game.process_next_craft()

    def test_queue_request_fails_if_materials_spent_while_waiting(self) -> None:
        self.game.player.add_item("kayu", 1)
        self.game.player.add_item("serat", 2)
        self.game.enqueue_craft("obor")
        self.game.player.remove_item("kayu", 1)

        result = self.game.process_next_craft()
        self.assertEqual(result["type"], "craft_failed")
        self.assertIn("kayu", result["missing"])
        self.assertEqual(self.game.player.inventory.get_quantity("serat"), 2)
        self.assertTrue(self.game.craft_queue.is_empty())

    # ------------------------------------------------------------------- undo
    def test_undo_collect_returns_resource_to_area(self) -> None:
        self.game.move("forest")
        self.game.collect("kayu", 2)
        result = self.game.undo()
        self.assertTrue(result["success"])
        self.assertEqual(self.game.areas["forest"].available("kayu"), 5)
        self.assertEqual(self.game.player.inventory.get_quantity("kayu"), 0)

    def test_undo_empty_stack(self) -> None:
        result = self.game.undo()
        self.assertFalse(result["success"])
        self.assertIn("Tidak ada tindakan", result["message"])

    def test_undo_only_reverts_latest_collect(self) -> None:
        self.game.move("forest")
        self.game.collect("serat", 1)
        self.game.collect("kayu", 2)
        self.game.undo()
        self.assertEqual(self.game.player.inventory.get_quantity("kayu"), 0)
        self.assertEqual(self.game.player.inventory.get_quantity("serat"), 1)

    def test_undo_rejected_after_materials_used_for_crafting(self) -> None:
        # Batu dikumpulkan lebih dulu, lalu kayu, sehingga aksi teratas = kayu.
        self.game.move("cave")
        self.game.collect("batu", 1)
        self.game.move("mountain")
        self.game.move("forest")
        self.game.collect("kayu", 2)
        self.game.craft("kapak_sederhana")

        result = self.game.undo()
        self.assertFalse(result["success"])
        self.assertIn("ditolak", result["message"])
        self.assertEqual(self.game.player.inventory.get_quantity("kapak_sederhana"), 1)
        self.assertIn("ditolak", self.game.history_display()[-1]["activity"])

    # --------------------------------------------------------------- riwayat
    def test_history_records_activity_in_order(self) -> None:
        self.game.move("forest")
        self.game.collect("kayu", 2)
        self.game.undo()
        activities = [entry["activity"] for entry in self.game.history_display()]
        self.assertEqual(activities[0], "Berpindah dari Beach ke Forest.")
        self.assertEqual(activities[1], "Mengumpulkan 2 Kayu di Forest.")
        self.assertEqual(activities[2], "Membatalkan pengumpulan 2 Kayu di Forest.")

    # ----------------------------------------------------------------- tujuan
    def test_goal_completed_after_visiting_all_and_crafting(self) -> None:
        path = ["forest", "river", "waterfall", "mountain", "cave", "beach"]
        for area_id in path:
            self.game.move(area_id)
        self.assertEqual(self.game.goal_progress()["visited_areas"], 6)
        self.assertFalse(self.game.goal_completed())

        self.game.player.add_item("kayu", 1)
        self.game.player.add_item("serat", 2)
        self.game.craft("obor")
        self.assertTrue(self.game.goal_completed())


if __name__ == "__main__":
    unittest.main()
