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

    def test_travel_reaches_unlocked_area_via_shortest_route(self) -> None:
        self.game.move("river")
        area = self.game.travel("swamp")
        self.assertEqual(area.area_id, "swamp")
        self.assertEqual(self.game.player.current_area, "swamp")
        self.assertIn("swamp", self.game.visited_areas)
        self.assertIn("river", self.game.visited_areas)
        self.assertIn("beach", self.game.visited_areas)

    def test_visited_set_has_no_duplicates(self) -> None:
        self.game.move("forest")
        self.game.move("beach")
        self.game.move("forest")
        self.assertEqual(self.game.visited_areas, {"beach", "forest"})
        self.assertEqual(len(self.game.visited_display()), 2)

    def test_bfs_and_reachable_areas(self) -> None:
        order = [area.area_id for area in self.game.bfs_order()]
        self.assertEqual(
            order,
            [
                "beach",
                "forest",
                "river",
                "cave",
                "plains",
                "mountain",
                "waterfall",
                "swamp",
            ],
        )
        self.assertEqual(len(self.game.reachable_areas()), 3)

    def test_route_beach_to_mountain_goes_through_forest(self) -> None:
        route = [area.area_id for area in self.game.path_to("mountain")]
        self.assertEqual(route, ["beach", "forest", "mountain"])

    def test_locked_area_cannot_be_entered_by_travel(self) -> None:
        with self.assertRaises(ValueError) as context:
            self.game.travel("mountain")
        self.assertIn("Forest", str(context.exception))
        self.assertIn("terkunci", str(context.exception))
        self.assertEqual(self.game.player.current_area, "beach")
        self.assertEqual(self.game.visited_areas, {"beach"})

    def test_area_unlocks_after_prerequisite_visited(self) -> None:
        self.game.move("forest")
        area = self.game.travel("mountain")
        self.assertEqual(area.area_id, "mountain")
        self.assertIn("mountain", self.game.visited_areas)

    def test_mountain_can_travel_directly_to_waterfall(self) -> None:
        self.game.move("forest")
        self.game.move("mountain")
        self.assertIn("waterfall", {area.area_id for area in self.game.reachable_areas()})
        area = self.game.travel("waterfall")
        self.assertEqual(area.area_id, "waterfall")
        self.assertIn("waterfall", self.game.visited_areas)

    def test_river_can_travel_directly_to_waterfall(self) -> None:
        self.game.move("river")
        self.assertIn("waterfall", {area.area_id for area in self.game.reachable_areas()})
        area = self.game.travel("waterfall")
        self.assertEqual(area.area_id, "waterfall")
        self.assertIn("waterfall", self.game.visited_areas)

    def test_waterfall_can_travel_directly_to_mountain(self) -> None:
        self.game.move("river")
        self.game.move("waterfall")
        self.assertIn("mountain", {area.area_id for area in self.game.reachable_areas()})
        area = self.game.travel("mountain")
        self.assertEqual(area.area_id, "mountain")
        self.assertIn("mountain", self.game.visited_areas)

    def test_waterfall_requires_river_or_mountain_and_swamp_requires_river(self) -> None:
        with self.assertRaises(ValueError) as context:
            self.game.travel("waterfall")
        self.assertIn("River atau Mountain", str(context.exception))
        with self.assertRaises(ValueError) as context:
            self.game.travel("swamp")
        self.assertIn("River", str(context.exception))
        self.game.move("river")
        self.assertEqual(self.game.travel("swamp").area_id, "swamp")

    def test_travel_cannot_skip_intermediate_area_even_if_visited(self) -> None:
        # Beach -> Forest -> Beach: Forest sudah dijelajahi, tetapi dari Beach
        # pemain tetap tidak boleh langsung menuju Mountain.
        self.game.move("forest")
        self.game.move("beach")
        with self.assertRaises(ValueError) as context:
            self.game.travel("mountain")
        self.assertIn("tidak terhubung langsung", str(context.exception))
        self.assertEqual(self.game.player.current_area, "beach")
        self.assertNotIn("mountain", self.game.visited_areas)

        self.assertEqual(self.game.travel("forest").area_id, "forest")
        self.assertEqual(self.game.travel("mountain").area_id, "mountain")

    def test_mountain_cannot_travel_directly_to_beach(self) -> None:
        self.game.move("forest")
        self.game.move("mountain")
        self.assertNotIn("beach", {area.area_id for area in self.game.reachable_areas()})
        with self.assertRaises(ValueError) as context:
            self.game.travel("beach")
        self.assertIn("tidak terhubung langsung", str(context.exception))
        self.assertEqual(self.game.player.current_area, "mountain")

    def test_reachable_areas_only_direct_neighbors(self) -> None:
        self.game.move("forest")
        self.game.move("mountain")
        reachable = {area.area_id for area in self.game.reachable_areas()}
        self.assertEqual(reachable, {"forest", "waterfall"})

    def test_locked_area_list_contains_unopened_areas(self) -> None:
        locked = {area.area_id for area in self.game.locked_areas()}
        self.assertEqual(locked, {"plains", "mountain", "waterfall", "swamp"})
        self.game.move("forest")
        locked = {area.area_id for area in self.game.locked_areas()}
        self.assertEqual(locked, {"waterfall", "swamp"})
        self.game.move("mountain")
        locked = {area.area_id for area in self.game.locked_areas()}
        self.assertEqual(locked, {"swamp"})

    # ------------------------------------------------------------ pengumpulan
    def test_collect_updates_area_and_inventory(self) -> None:
        self.game.move("forest")
        self.game.collect("kayu", 2)
        self.assertEqual(self.game.areas["forest"].available("kayu"), 48)
        self.assertEqual(self.game.player.inventory.get_quantity("kayu"), 2)
        self.assertEqual(
            self.game.history_display()[-1]["activity"],
            "Mengumpulkan 2 Kayu di Forest.",
        )

    def test_collect_more_than_available_rejected(self) -> None:
        self.game.move("forest")
        with self.assertRaises(ValueError):
            self.game.collect("kayu", 99)
        self.assertEqual(self.game.areas["forest"].available("kayu"), 50)
        self.assertTrue(self.game.player.inventory.is_empty())

    def test_collect_zero_or_negative_rejected(self) -> None:
        self.game.move("forest")
        for quantity in (0, -2):
            with self.assertRaises(ValueError):
                self.game.collect("kayu", quantity)
        self.assertEqual(self.game.player.inventory.get_quantity("kayu"), 0)

    def test_collect_exhausted_resource_rejected(self) -> None:
        self.game.move("cave")
        self.game.collect("batu", 50)
        with self.assertRaises(ValueError):
            self.game.collect("batu", 1)

    def test_fish_requires_fishing_rod(self) -> None:
        self.game.move("river")
        with self.assertRaises(ValueError) as context:
            self.game.collect("ikan", 1)
        self.assertIn("Pancing", str(context.exception))
        self.assertEqual(self.game.areas["river"].available("ikan"), 30)

        self.game.player.add_item("pancing", 1)
        self.game.collect("ikan", 1)
        self.assertEqual(self.game.player.inventory.get_quantity("ikan"), 1)

    def test_meat_and_hide_require_hunting_weapon(self) -> None:
        self.game.move("forest")
        self.game.move("plains")
        for item_id in ("daging", "kulit_hewan"):
            with self.assertRaises(ValueError):
                self.game.collect(item_id, 1)

        self.game.player.add_item("tombak", 1)
        self.game.collect("daging", 1)
        self.game.collect("kulit_hewan", 1)
        self.assertEqual(self.game.player.inventory.get_quantity("daging"), 1)
        self.assertEqual(self.game.player.inventory.get_quantity("kulit_hewan"), 1)

    def test_charcoal_is_crafted_not_gathered(self) -> None:
        self.assertNotIn("arang", self.game.areas["cave"].resources)
        self.game.player.add_item("kayu", 3)
        result = self.game.craft("arang")
        self.assertEqual(result["result_item_id"], "arang")
        self.assertEqual(self.game.player.inventory.get_quantity("arang"), 1)
        self.assertEqual(self.game.player.inventory.get_quantity("kayu"), 0)

    def test_simple_house_requires_building_components(self) -> None:
        with self.assertRaises(ValueError) as context:
            self.game.craft("rumah_sederhana")
        self.assertIn("Pondasi kayu", str(context.exception))

        self.game.player.add_item("pondasi_kayu", 1)
        self.game.player.add_item("dinding_kayu", 1)
        self.game.player.add_item("atap_daun", 1)
        self.game.craft("rumah_sederhana")
        self.assertEqual(self.game.player.inventory.get_quantity("rumah_sederhana"), 1)
        self.assertEqual(self.game.player.inventory.get_quantity("pondasi_kayu"), 0)
        self.assertEqual(self.game.player.inventory.get_quantity("dinding_kayu"), 0)
        self.assertEqual(self.game.player.inventory.get_quantity("atap_daun"), 0)

    def test_house_is_placed_in_allowed_area(self) -> None:
        self.game.move("forest")
        self.game.player.add_item("pondasi_kayu", 1)
        self.game.player.add_item("dinding_kayu", 1)
        self.game.player.add_item("atap_daun", 1)
        self.game.craft("rumah_sederhana")
        self.assertEqual(self.game.buildings["forest"], ["rumah_sederhana"])
        self.assertIn("Rumah sederhana", self.game.area_buildings_display("forest"))
        self.assertEqual(
            self.game.history_display()[-1]["activity"],
            "Membangun Rumah sederhana di Forest.",
        )

    def test_house_cannot_be_built_in_cave(self) -> None:
        self.game.move("cave")
        self.game.player.add_item("pondasi_kayu", 1)
        self.game.player.add_item("dinding_kayu", 1)
        self.game.player.add_item("atap_daun", 1)
        with self.assertRaises(ValueError) as context:
            self.game.craft("rumah_sederhana")
        self.assertIn("hanya dapat dibangun", str(context.exception))
        self.assertEqual(self.game.player.inventory.get_quantity("pondasi_kayu"), 1)
        self.assertEqual(self.game.buildings["cave"], [])

    def test_queued_house_fails_if_processed_in_wrong_area(self) -> None:
        self.game.player.add_item("pondasi_kayu", 1)
        self.game.player.add_item("dinding_kayu", 1)
        self.game.player.add_item("atap_daun", 1)
        self.game.enqueue_craft("rumah_sederhana")
        self.game.move("cave")
        result = self.game.process_next_craft()
        self.assertEqual(result["type"], "craft_failed")
        self.assertIn("hanya dapat dibangun", result["message"])
        self.assertEqual(self.game.player.inventory.get_quantity("pondasi_kayu"), 1)
        self.assertEqual(self.game.buildings["cave"], [])

    def test_leather_clothing_crafted_from_hide_and_rope(self) -> None:
        with self.assertRaises(ValueError):
            self.game.craft("pakaian_kulit")
        self.game.player.add_item("kulit_hewan", 3)
        self.game.player.add_item("tali", 2)
        self.game.craft("pakaian_kulit")
        self.assertEqual(self.game.player.inventory.get_quantity("pakaian_kulit"), 1)
        self.assertEqual(self.game.player.inventory.get_quantity("kulit_hewan"), 0)
        self.assertEqual(self.game.player.inventory.get_quantity("tali"), 0)

    def test_cooking_recipes_produce_food(self) -> None:
        self.game.player.add_item("ikan", 1)
        self.game.player.add_item("daging", 1)
        self.game.player.add_item("arang", 2)
        self.game.craft("ikan_bakar")
        self.game.craft("daging_bakar")
        self.assertEqual(self.game.player.inventory.get_quantity("ikan_bakar"), 1)
        self.assertEqual(self.game.player.inventory.get_quantity("daging_bakar"), 1)
        self.assertEqual(self.game.player.inventory.get_quantity("arang"), 0)

    # ----------------------------------------------------------- respawn
    def test_respawn_after_move_restores_depleted_resource(self) -> None:
        self.game.move("cave")
        self.game.collect("batu", 50)
        self.assertEqual(self.game.areas["cave"].available("batu"), 0)
        self.game.move("beach")
        # 25% dari kapasitas maksimum 50 = 13 unit.
        self.assertEqual(self.game.areas["cave"].available("batu"), 13)

    def test_rest_respawns_without_exceeding_capacity(self) -> None:
        self.game.move("forest")
        self.game.collect("kayu", 30)
        self.game.rest()
        self.assertEqual(self.game.areas["forest"].available("kayu"), 33)
        self.game.rest()
        # Tidak pernah melebihi kapasitas awal 50.
        self.assertEqual(self.game.areas["forest"].available("kayu"), 46)
        self.game.rest()
        self.assertEqual(self.game.areas["forest"].available("kayu"), 50)
        self.assertEqual(self.game.areas["beach"].available("kayu"), 20)

    # ------------------------------------------------------------------ craft
    def test_craft_success_consumes_materials(self) -> None:
        self.game.player.add_item("bilah_batu", 1)
        self.game.player.add_item("kayu", 1)
        self.game.player.add_item("serat", 1)
        result = self.game.craft("kapak_sederhana")
        self.assertEqual(result["result_name"], "Kapak sederhana")
        self.assertEqual(self.game.player.inventory.get_quantity("kapak_sederhana"), 1)
        self.assertEqual(self.game.player.inventory.get_quantity("bilah_batu"), 0)
        self.assertEqual(self.game.player.inventory.get_quantity("kayu"), 0)
        self.assertEqual(self.game.player.inventory.get_quantity("serat"), 0)

    def test_stone_weapon_requires_tools_blade_and_assembly(self) -> None:
        self.game.player.add_item("batu", 6)
        self.game.player.add_item("kayu", 2)
        self.game.player.add_item("serat", 2)

        # Belum punya palu batu dan batu asah: bilah batu tidak bisa dibuat.
        with self.assertRaises(ValueError) as context:
            self.game.craft("bilah_batu")
        self.assertIn("Palu batu", str(context.exception))

        self.game.craft("palu_batu")   # 2 batu + 1 kayu
        self.game.craft("batu_asah")   # 2 batu
        self.game.craft("bilah_batu")  # 2 batu, alat tidak dikonsumsi
        self.assertEqual(self.game.player.inventory.get_quantity("bilah_batu"), 1)
        self.assertEqual(self.game.player.inventory.get_quantity("palu_batu"), 1)
        self.assertEqual(self.game.player.inventory.get_quantity("batu_asah"), 1)

        self.game.craft("pedang_batu")  # bilah + kayu + 2 serat
        self.assertEqual(self.game.player.inventory.get_quantity("pedang_batu"), 1)
        self.assertEqual(self.game.player.inventory.get_quantity("bilah_batu"), 0)
        self.assertEqual(self.game.player.inventory.get_quantity("batu_asah"), 1)

    def test_queue_fails_if_required_tool_is_missing_when_processed(self) -> None:
        self.game.player.add_item("batu", 4)
        self.game.player.add_item("kayu", 1)
        self.game.player.add_item("serat", 1)
        self.game.craft("palu_batu")
        self.game.craft("batu_asah")
        self.game.player.add_item("batu", 2)
        self.game.enqueue_craft("bilah_batu")
        self.game.player.remove_item("batu_asah", 1)

        result = self.game.process_next_craft()
        self.assertEqual(result["type"], "craft_failed")
        self.assertIn("batu_asah", result["missing_tools"])
        self.assertEqual(self.game.player.inventory.get_quantity("batu"), 2)

    def test_craft_without_materials_does_not_change_inventory(self) -> None:
        self.game.player.add_item("kayu", 2)
        with self.assertRaises(ValueError) as context:
            self.game.craft("kapak_sederhana")
        self.assertIn("Bilah batu", str(context.exception))
        self.assertEqual(self.game.player.inventory.get_quantity("kayu"), 2)
        self.assertEqual(self.game.player.inventory.get_quantity("kapak_sederhana"), 0)

    def test_queue_fifo_processing(self) -> None:
        self.game.player.add_item("kayu", 10)
        self.game.player.add_item("serat", 10)
        self.game.player.add_item("batu", 10)
        self.game.player.add_item("arang", 10)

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
        self.game.player.add_item("arang", 1)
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
        self.assertEqual(self.game.areas["forest"].available("kayu"), 50)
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
        self.game.move("beach")
        self.game.move("forest")
        self.game.collect("serat", 1)
        self.game.collect("kayu", 2)
        self.game.player.add_item("bilah_batu", 1)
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
        path = [
            "forest",
            "plains",
            "forest",
            "mountain",
            "forest",
            "beach",
            "river",
            "waterfall",
            "river",
            "swamp",
            "river",
            "beach",
            "cave",
        ]
        for area_id in path:
            self.game.move(area_id)
        self.assertEqual(self.game.goal_progress()["visited_areas"], 8)
        self.assertFalse(self.game.goal_completed())

        self.game.player.add_item("kayu", 1)
        self.game.player.add_item("serat", 2)
        self.game.player.add_item("arang", 1)
        self.game.craft("obor")
        self.assertTrue(self.game.goal_completed())

    def test_goal_requires_equipment_not_material_or_building(self) -> None:
        for area_id in [
            "forest",
            "plains",
            "forest",
            "mountain",
            "waterfall",
            "mountain",
            "forest",
            "beach",
            "river",
            "swamp",
            "river",
            "beach",
            "cave",
        ]:
            self.game.travel(area_id)
        self.assertEqual(self.game.goal_progress()["visited_areas"], 8)
        self.game.player.add_item("serat", 3)
        self.game.craft("tali")
        self.assertFalse(self.game.goal_completed())
        self.assertFalse(self.game.goal_progress()["has_crafted"])

        self.game.player.add_item("kayu", 3)
        self.game.craft("papan")
        self.assertFalse(self.game.goal_completed())

        self.game.player.add_item("batu", 2)
        self.game.craft("palu_batu")
        self.assertTrue(self.game.goal_completed())


if __name__ == "__main__":
    unittest.main()
