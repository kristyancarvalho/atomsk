import isolation
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "tests/data/bar-layout-cases.json").read_text(encoding="utf-8"))


def load_cli():
    loader = importlib.machinery.SourceFileLoader("atomsk_bar_order_cli", str(ROOT / "scripts/atomsk-shell"))
    specification = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(specification)
    loader.exec_module(module)
    return module


CLI = load_cli()


class BarLayoutHelperTests(unittest.TestCase):
    def test_the_default_layout_matches_the_shipped_configuration(self):
        shipped = json.loads((ROOT / "config/user.json").read_text(encoding="utf-8"))["shell"]["bar"]["layout"]
        self.assertEqual(shipped, CASES["default"])
        self.assertEqual(CLI.BAR_LAYOUT_DEFAULTS, CASES["default"])
        self.assertEqual(sorted(name for names in shipped.values() for name in names), sorted(CLI.BAR_ITEMS))

    def test_normalization(self):
        for case in CASES["normalize"]:
            with self.subTest(case=case["name"]):
                self.assertEqual(CLI.normalize_bar_layout(case["input"]), case["expected"])

    def test_moves(self):
        for case in CASES["move"]:
            with self.subTest(case=case["name"]):
                if case.get("error"):
                    with self.assertRaises(SystemExit):
                        CLI.move_in_layout(case["layout"], case["item"], case["zone"], case["index"])
                else:
                    self.assertEqual(CLI.move_in_layout(case["layout"], case["item"], case["zone"], case["index"]), case["expected"])

    def test_widget_columns_normalize_and_move(self):
        self.assertEqual([list(names) for names in CLI.WIDGET_COLUMN_DEFAULTS], CASES["widgetDefault"])
        shipped = json.loads((ROOT / "config/user.json").read_text(encoding="utf-8"))["shell"]["widgetLayout"]["columns"]
        self.assertEqual(shipped, CASES["widgetDefault"])
        self.assertEqual(sorted(name for names in shipped for name in names), sorted(CLI.WIDGETS))
        for case in CASES["widgetNormalize"]:
            with self.subTest(case=case["name"]):
                self.assertEqual(CLI.normalize_widget_columns(case["input"]), case["expected"])
        for case in CASES["widgetMove"]:
            with self.subTest(case=case["name"]):
                self.assertEqual(CLI.move_widget_column(case["layout"], case["item"], case["column"], case["index"]), case["expected"])

    def test_the_bar_state_always_carries_a_valid_layout(self):
        self.assertEqual(CLI.bar_state({})["layout"], CASES["default"])
        stored = {"shell": {"bar": {"layout": {"start": ["clock"], "center": 4, "end": None}}}}
        state = CLI.bar_state(stored)
        self.assertEqual(state["layout"]["start"][0], "clock")
        self.assertEqual(sorted(name for names in state["layout"].values() for name in names), sorted(CLI.BAR_ITEMS))


if __name__ == "__main__":
    unittest.main()
