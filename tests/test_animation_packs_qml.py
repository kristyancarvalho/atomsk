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


class AnimationPackQmlTests(unittest.TestCase):
    @unittest.skipUnless(RUNNER.exists(), "qmltestrunner is not installed")
    def test_design_applies_every_pack_and_survives_broken_ones(self):
        packs = json.loads((ROOT / "config/theme/presets.json").read_text(encoding="utf-8"))["animationPacks"]
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            harness = base / "harness"
            harness.mkdir()
            shutil.copy(ROOT / "tests/qml/tst_animation_packs.qml", base)
            shutil.copy(ROOT / "config/quickshell/Design.qml", harness / "Design.qml")
            (harness / "Packs.qml").write_text(
                "pragma Singleton\nimport QtQuick\nQtObject {\n    readonly property var data: " + json.dumps(packs) + "\n}\n",
                encoding="utf-8",
            )
            (harness / "qmldir").write_text("singleton Design 1.0 Design.qml\nsingleton Packs 1.0 Packs.qml\n", encoding="utf-8")
            result = subprocess.run(
                [str(RUNNER), "-input", str(base / "tst_animation_packs.qml")],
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
