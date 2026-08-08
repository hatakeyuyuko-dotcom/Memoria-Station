import importlib.util
import pathlib
import shutil
import tempfile
import unittest


MODULE_PATH = pathlib.Path(__file__).parents[1] / "第二关-午夜特快" / "detective_l2.py"
CORE = [
    "anonymous_letter_card",
    "passenger_list_note",
    "wife_testimony_time",
    "door_gap_height",
    "needle_hole_metal",
    "metal_tube_residue",
    "painter_entered_daytime",
    "timeline_overlap_card",
]


class Level2TrueEndingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = pathlib.Path(tempfile.mkdtemp(prefix="memoria_l2_test_"))
        copied = cls.temp_dir / "detective_l2.py"
        shutil.copy2(MODULE_PATH, copied)
        spec = importlib.util.spec_from_file_location("detective_l2_test", copied)
        cls.game = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.game)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def fresh_state(self):
        state = self.game._init_state("normal")
        state["turn"] = 1
        return state

    def test_generated_cards_do_not_reduce_core_progress(self):
        board = CORE[:7] + [
            "needle_injection_card",
            "death_window_card",
            "false_identity_card",
        ] + CORE[7:]
        self.assertEqual(self.game._count_correct_core_cards(board), 8)

    def test_timeline_card_can_follow_interleaved_generated_cards(self):
        state = self.fresh_state()
        state["generated_cards"] = [
            {"id": "needle_injection_card", "name": "针刺注射入毒", "is_generated": True},
            {"id": "death_window_card", "name": "毒发窗口期推算", "is_generated": True},
            {"id": "false_identity_card", "name": "替代身份", "is_generated": True},
            {"id": "timeline_overlap_card", "name": "时间线重叠矛盾", "is_generated": True},
        ]
        board = CORE[:7] + [
            "needle_injection_card",
            "death_window_card",
            "false_identity_card",
        ]
        result = self.game._add_card_to_board("timeline_overlap_card", board, state)
        self.assertIs(result, True)
        self.assertEqual(self.game._count_correct_core_cards(board, state), 8)

    def test_sleep_posture_timeline_path_counts_for_true_ending(self):
        state = self.fresh_state()
        state["reasoning_board"] = CORE + ["needle_injection_card"]
        state["generated_cards"] = [
            {"id": "needle_injection_card", "name": "针刺注射入毒", "is_generated": True}
        ]
        state["sleep_posture_measured"] = True
        state["revenge_motive_known"] = True
        result = self.game._cmd_accuse("妻子 门缝针刺注射", state)
        self.assertEqual(state["ending"], "true")
        self.assertIn("真结局", result)


if __name__ == "__main__":
    unittest.main()
