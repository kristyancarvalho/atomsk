import isolation
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
QML = ROOT / "config/quickshell"
RUNNER = Path("/usr/lib/qt6/bin/qmltestrunner")


class ReorderChipsQmlTests(unittest.TestCase):
    @unittest.skipUnless(RUNNER.exists(), "qmltestrunner is not installed")
    def test_dragging_and_keys_report_the_new_position(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            harness = base / "harness"
            harness.mkdir()
            shutil.copy(ROOT / "tests/qml/tst_reorder_chips.qml", base)
            shutil.copy(QML / "Design.qml", harness / "Design.qml")
            for name in ("ReorderChips", "ToggleChip"):
                source = (QML / f"components/{name}.qml").read_text(encoding="utf-8")
                (harness / f"{name}.qml").write_text(source.replace('import ".."\n', ""), encoding="utf-8")
            (harness / "StatusIcon.qml").write_text("import QtQuick\nItem { property string name; property int iconSize; property color color }\n", encoding="utf-8")
            (harness / "qmldir").write_text(
                "singleton Design 1.0 Design.qml\nReorderChips 1.0 ReorderChips.qml\nToggleChip 1.0 ToggleChip.qml\nStatusIcon 1.0 StatusIcon.qml\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [str(RUNNER), "-input", str(base / "tst_reorder_chips.qml")],
                env=dict(os.environ, QT_QPA_PLATFORM="offscreen"),
                text=True,
                capture_output=True,
                timeout=120,
                check=False,
            )
            output = result.stdout + result.stderr
            self.assertEqual(result.returncode, 0, output)
            self.assertRegex(output, r"Totals: 9 passed, 0 failed")


if __name__ == "__main__":
    unittest.main()
