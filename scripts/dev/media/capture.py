import json
import math
import os
from pathlib import Path
import re
import subprocess
import time

ROOT = Path(__file__).resolve().parents[3]
RUN = ROOT / "scripts/dev/media/run"
BASE = Path(os.environ.get("ATOMSK_MEDIA_DIR", Path.home() / ".cache/atomsk-media"))
SHELL_QML = ROOT / "config/quickshell/shell.qml"
POINTER = BASE / "bin/atomsk-pointer"
WIDTH, HEIGHT = 1920, 1080
LEFT_BUTTON = 272
RIGHT_BUTTON = 273
WALLPAPERS = ROOT / "wallpapers"


def run(*arguments, check=True, timeout=120, stdin=None):
    return subprocess.run([str(RUN), *map(str, arguments)], text=True, capture_output=True, check=check, timeout=timeout, input=stdin)


def cli(*arguments):
    return run("atomsk-shell", *arguments).stdout.strip()


def ipc(function, *arguments):
    return run("qs", "-p", SHELL_QML, "ipc", "call", "shell", function, *arguments, check=False).stdout.strip()


def dispatch(code):
    return run("hyprctl", "dispatch", code).stdout.strip()


def lua(value):
    return json.dumps(value, ensure_ascii=False)


def spawn(command):
    dispatch(f"hl.dsp.exec_cmd({lua(command)})")


def clients():
    return json.loads(run("hyprctl", "clients", "-j").stdout)


def close_windows(*classes):
    for client in clients():
        if not classes or client["class"] in classes:
            dispatch(f'hl.dsp.window.kill({{ window = "address:{client["address"]}" }})')
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline and any(not classes or item["class"] in classes for item in clients()):
        time.sleep(0.2)


def wait_for_window(window_class, timeout=15):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if any(item["class"] == window_class and item["mapped"] for item in clients()):
            time.sleep(0.8)
            return True
        time.sleep(0.2)
    raise RuntimeError(f"window {window_class} did not open")


def focus_window(window_class):
    dispatch(f'hl.dsp.focus({{ window = "class:{window_class}" }})')


def settle(seconds):
    time.sleep(seconds)


def grim(path, geometry=None):
    arguments = ["grim"]
    if geometry:
        arguments += ["-g", geometry]
    run(*arguments, path)
    return path


def cursor_position():
    x, y = run("hyprctl", "cursorpos").stdout.strip().split(",")
    return int(x), int(y)


def ease(value):
    return 3 * value * value - 2 * value * value * value


class Pointer:
    def __init__(self):
        self.process = subprocess.Popen([str(RUN), str(POINTER), str(WIDTH), str(HEIGHT)], stdin=subprocess.PIPE, text=True)
        self.x, self.y = cursor_position()

    def send(self, line):
        self.process.stdin.write(line + "\n")
        self.process.stdin.flush()

    def jump(self, x, y):
        self.x, self.y = int(x), int(y)
        self.send(f"move {self.x} {self.y}")

    def glide(self, x, y, seconds=0.8, rate=60):
        steps = max(1, int(seconds * rate))
        start_x, start_y = self.x, self.y
        for step in range(1, steps + 1):
            progress = ease(step / steps)
            self.jump(start_x + (x - start_x) * progress, start_y + (y - start_y) * progress)
            time.sleep(1 / rate)

    def click(self, button=LEFT_BUTTON, hold=0.08):
        self.send(f"down {button}")
        time.sleep(hold)
        self.send(f"up {button}")
        time.sleep(0.15)

    def press(self, button=LEFT_BUTTON):
        self.send(f"down {button}")

    def release(self, button=LEFT_BUTTON):
        self.send(f"up {button}")

    def drag(self, x, y, seconds=0.8):
        self.press()
        time.sleep(0.15)
        self.glide(x, y, seconds)
        time.sleep(0.1)
        self.release()
        time.sleep(0.2)

    def scroll(self, amount):
        self.send(f"scroll {amount}")

    def close(self):
        try:
            self.send("quit")
            self.process.wait(timeout=3)
        except (OSError, subprocess.SubprocessError):
            self.process.kill()


def link(target, name):
    path = BASE / "config" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink() or path.exists():
        path.unlink()
    path.symlink_to(target)


def prepare_home():
    home = BASE / "home"
    theme = BASE / "cache/atomsk/theme"
    for folder in ("Documents", "Pictures", "Music", "Downloads", "Projects/atomsk-demo/src"):
        (home / folder).mkdir(parents=True, exist_ok=True)
    notes = {
        "Documents/notes.md": "# Notes\n\n- Try the Gruvbox palette\n- Reorder the bar items\n- Pick a new animation pack\n",
        "Documents/todo.txt": "ship the new wallpapers\nrecord the tour\n",
        "Projects/atomsk-demo/README.md": "# atomsk-demo\n\nA small project used to show the shell.\n",
        "Projects/atomsk-demo/src/main.py": "def greet(name):\n    return f\"Hello, {name}!\"\n\n\nif __name__ == \"__main__\":\n    print(greet(\"Atomsk\"))\n",
    }
    for relative, content in notes.items():
        (home / relative).write_text(content, encoding="utf-8")
    dotconfig = home / ".config"
    if not dotconfig.is_symlink():
        if dotconfig.exists():
            subprocess.run(["rm", "-rf", str(dotconfig)], check=True)
        dotconfig.symlink_to(BASE / "config")
    link(ROOT / "config/kitty/kitty.conf", "kitty/kitty.conf")
    link(theme / "starship.toml", "starship.toml")
    link(theme / "tmux.conf", "tmux/theme.conf")
    link(ROOT / "config/tmux/tmux.conf", "../home/.tmux.conf")
    link(theme / "gtk-3.0/settings.ini", "gtk-3.0/settings.ini")
    link(theme / "gtk-4.0/settings.ini", "gtk-4.0/settings.ini")
    link(ROOT / "config/qt6ct/qt6ct.conf", "qt6ct/qt6ct.conf")
    link(ROOT / "config/Kvantum/kvantum.kvconfig", "Kvantum/kvantum.kvconfig")
    link(theme / "kvantum/Atomsk", "Kvantum/Atomsk")
    fastfetch = BASE / "config/fastfetch"
    fastfetch.mkdir(parents=True, exist_ok=True)
    source = theme / "fastfetch/config.jsonc"
    if source.is_file():
        text = source.read_text(encoding="utf-8")
        text = re.sub(r'("type": "title",\s*"format": )"[^"]*"', lambda match: match.group(1) + '"{##3982bb}atomsk{##7f7f82}@{##a2b2ce}shell{#}"', text, count=1)
        (fastfetch / "config.jsonc").write_text(text, encoding="utf-8")
    project = home / "Projects/atomsk-demo"
    if not (project / ".git").exists():
        git = ["git", "-c", "user.name=Atomsk", "-c", "user.email=demo@example.invalid", "-C", str(project)]
        subprocess.run([*git, "init", "-q", "-b", "main"], check=True)
        subprocess.run([*git, "add", "."], check=True)
        subprocess.run([*git, "commit", "-q", "-m", "initial commit"], check=True)
    rc = home / ".demo-bashrc"
    rc.write_text(
        "export STARSHIP_CONFIG=\"$XDG_CONFIG_HOME/starship.toml\"\n"
        "export PS1='\\w \\$ '\n"
        "PROMPT_COMMAND='printf \"\\033]0;%s\\007\" \"${PWD##*/}\"'\n"
        "command -v starship >/dev/null 2>&1 && eval \"$(starship init bash)\"\n",
        encoding="utf-8",
    )


def terminal(window_class, command=None):
    rc = BASE / "home/.demo-bashrc"
    folder = BASE / "home/Projects/atomsk-demo"
    line = f"kitty --class {window_class} --directory {folder} bash --rcfile {rc}"
    if command:
        line = f"kitty --class {window_class} --directory {folder} bash --rcfile {rc} -ic {json.dumps(command + '; exec bash --rcfile ' + str(rc))}"
    spawn(line)


STAGING = BASE / "shots"
PLAYER = ROOT / "scripts/dev/media/fakeplayer.py"
_player = None


def start_player():
    global _player
    if _player is None or _player.poll() is not None:
        _player = subprocess.Popen([str(RUN), "python3", str(PLAYER)])
        time.sleep(2)


def stop_player():
    global _player
    if _player is not None:
        _player.terminate()
        _player = None
        run("pkill", "-f", "fakeplayer.py", check=False)


def wait_theme(seconds=3.5):
    time.sleep(seconds)


def set_mode(mode):
    cli("theme", "set", mode)
    wait_theme()


def reset_state(wallpaper="abyss", language="en", palette="wallpaper"):
    close_windows()
    ipc("close")
    cli("settings", "reset")
    cli("language", "set", language)
    cli("theme", "palette", "set", palette)
    cli("wallpaper", "set", str(WALLPAPERS / f"{wallpaper}.png"))
    cli("theme", "set", "dark")
    wait_theme(5)


def notify(application, summary, body, urgency="normal"):
    run("notify-send", "-a", application, "-u", urgency, summary, body, check=False)


def fill_clipboard(items):
    for item in items:
        subprocess.Popen([str(RUN), "wl-copy", item], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)


def open_panel(function, wait=1.4):
    ipc(function)
    time.sleep(wait)


def hover_bar(pointer, wait=1.2):
    pointer.glide(960, 70, 0.4)
    pointer.glide(960, 30, 0.5)
    time.sleep(wait)


def park(pointer):
    pointer.glide(1700, 960, 0.5)
    time.sleep(0.8)


CLIPS = BASE / "clips"
_missing_input_warned = False


def type_text(text, delay=90):
    for index in range(0, len(text), 1):
        keyboard_send("type " + text[index])
        time.sleep(delay / 1000)


def press_key(*names):
    for name in names:
        keyboard_send("key " + name)
        time.sleep(0.12)


class Recorder:
    def __init__(self, name):
        CLIPS.mkdir(parents=True, exist_ok=True)
        self.path = CLIPS / f"{name}.mkv"
        self.path.unlink(missing_ok=True)
        self.process = subprocess.Popen([str(RUN), "wf-recorder", "-f", str(self.path), "-r", "30", "-c", "libx264", "-p", "preset=veryfast", "-p", "crf=17", "-x", "yuv420p"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.5)

    def stop(self):
        self.process.send_signal(2)
        try:
            self.process.wait(timeout=20)
        except subprocess.TimeoutExpired:
            self.process.kill()
        return self.path

    def __enter__(self):
        return self

    def __exit__(self, *exception):
        self.stop()


def hover_vertical(pointer, wait=2.5):
    pointer.glide(60, 540, 0.6)
    pointer.glide(30, 540, 0.4)
    time.sleep(wait)
    park(pointer)


def restart_session():
    session = ROOT / "scripts/dev/media/session"
    subprocess.run([str(session), "stop"], capture_output=True, check=False)
    time.sleep(2)
    subprocess.run(["hyprctl", "dispatch", 'hl.dsp.focus({ monitor = "HDMI-A-1" })'], capture_output=True, check=False)
    subprocess.Popen([str(session), "start"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    deadline = time.monotonic() + 40
    while time.monotonic() < deadline:
        found = subprocess.run(["hyprctl", "clients", "-j"], capture_output=True, text=True).stdout
        if '"class": "aquamarine"' in found:
            break
        time.sleep(0.5)
    time.sleep(1.5)
    subprocess.run(["hyprctl", "dispatch", 'hl.dsp.window.fullscreen({ mode = "fullscreen" })'], capture_output=True, check=False)
    time.sleep(14)


def lock():
    subprocess.Popen([str(RUN), "atomsk-shell", "lock"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


KEYBOARD = BASE / "bin/atomsk-keyboard"
_keyboard = None


def keyboard():
    global _keyboard
    if _keyboard is None or _keyboard.poll() is not None:
        _keyboard = subprocess.Popen([str(RUN), str(KEYBOARD), "85"], stdin=subprocess.PIPE, text=True)
        time.sleep(0.6)
    return _keyboard


def keyboard_send(line):
    process = keyboard()
    process.stdin.write(line + "\n")
    process.stdin.flush()


def stop_keyboard():
    global _keyboard
    if _keyboard is not None:
        try:
            keyboard_send("quit")
            _keyboard.wait(timeout=3)
        except (OSError, subprocess.SubprocessError):
            _keyboard.kill()
        _keyboard = None
