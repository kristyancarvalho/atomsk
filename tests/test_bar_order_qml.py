import isolation
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
RUNNER = Path("/usr/lib/qt6/bin/qmltestrunner")


class BarOrderQmlTests(unittest.TestCase):
    @unittest.skipUnless(RUNNER.exists(), "qmltestrunner is not installed")
    def test_design_normalizes_and_moves_like_the_cli(self):
        cases = json.loads((ROOT / "tests/data/bar-layout-cases.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            harness = base / "harness"
            harness.mkdir()
            shutil.copy(ROOT / "tests/qml/tst_bar_layout_cases.qml", base)
            shutil.copy(ROOT / "config/quickshell/Design.qml", harness / "Design.qml")
            (harness / "Cases.qml").write_text(
                "pragma Singleton\nimport QtQuick\nQtObject {\n    readonly property var data: " + json.dumps(cases) + "\n}\n",
                encoding="utf-8",
            )
            (harness / "qmldir").write_text("singleton Design 1.0 Design.qml\nsingleton Cases 1.0 Cases.qml\n", encoding="utf-8")
            result = subprocess.run(
                [str(RUNNER), "-input", str(base / "tst_bar_layout_cases.qml")],
                env=dict(os.environ, QT_QPA_PLATFORM="offscreen"),
                text=True,
                capture_output=True,
                timeout=120,
                check=False,
            )
            output = result.stdout + result.stderr
            self.assertEqual(result.returncode, 0, output)
            self.assertRegex(output, r"Totals: 5 passed, 0 failed")


if __name__ == "__main__":
    unittest.main()
