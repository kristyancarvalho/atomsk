import atexit
import os
import shutil
import tempfile

if not os.environ.get("ATOMSK_TEST_HOME"):
    home = tempfile.mkdtemp(prefix="atomsk-test-home-")
    os.environ["ATOMSK_TEST_HOME"] = home
    os.environ["HOME"] = home
    for name in (
        "XDG_DATA_HOME",
        "XDG_STATE_HOME",
        "XDG_CACHE_HOME",
        "XDG_CONFIG_HOME",
        "ATOMSK_CONFIG",
        "ATOMSK_CACHE_DIR",
        "ATOMSK_DEVELOPMENT",
        "HYPRLAND_INSTANCE_SIGNATURE",
        "WAYLAND_DISPLAY",
    ):
        os.environ.pop(name, None)
    atexit.register(shutil.rmtree, home, ignore_errors=True)
