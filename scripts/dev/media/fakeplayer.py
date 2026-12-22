#!/usr/bin/env python3
import sys
import time
from pathlib import Path

import gi

gi.require_version("Gio", "2.0")
from gi.repository import Gio, GLib

ROOT = Path(__file__).resolve().parents[3]
COVER = (ROOT / "assets/branding/logo-mark.png").as_uri()
TRACKS = (
    ("Midnight Drive", "Atomsk Ensemble", "Night Signals", 214),
    ("Paper Lanterns", "Halftone", "Comic Ink", 187),
    ("Orbit Lines", "Atomsk Ensemble", "Night Signals", 241),
)
XML = """
<node>
  <interface name="org.mpris.MediaPlayer2">
    <method name="Raise"/><method name="Quit"/>
    <property name="CanQuit" type="b" access="read"/>
    <property name="CanRaise" type="b" access="read"/>
    <property name="HasTrackList" type="b" access="read"/>
    <property name="Identity" type="s" access="read"/>
    <property name="SupportedUriSchemes" type="as" access="read"/>
    <property name="SupportedMimeTypes" type="as" access="read"/>
  </interface>
  <interface name="org.mpris.MediaPlayer2.Player">
    <method name="Next"/><method name="Previous"/><method name="Pause"/><method name="PlayPause"/><method name="Stop"/><method name="Play"/>
    <method name="Seek"><arg type="x" direction="in"/></method>
    <method name="SetPosition"><arg type="o" direction="in"/><arg type="x" direction="in"/></method>
    <property name="PlaybackStatus" type="s" access="read"/>
    <property name="Rate" type="d" access="readwrite"/>
    <property name="Metadata" type="a{sv}" access="read"/>
    <property name="Volume" type="d" access="readwrite"/>
    <property name="Position" type="x" access="read"/>
    <property name="MinimumRate" type="d" access="read"/>
    <property name="MaximumRate" type="d" access="read"/>
    <property name="CanGoNext" type="b" access="read"/>
    <property name="CanGoPrevious" type="b" access="read"/>
    <property name="CanPlay" type="b" access="read"/>
    <property name="CanPause" type="b" access="read"/>
    <property name="CanSeek" type="b" access="read"/>
    <property name="CanControl" type="b" access="read"/>
  </interface>
</node>
"""


class Player:
    def __init__(self, connection):
        self.connection = connection
        self.index = 0
        self.playing = True
        self.started = time.monotonic()
        self.offset = 38.0

    def position(self):
        elapsed = self.offset + (time.monotonic() - self.started if self.playing else 0)
        return int(min(elapsed, TRACKS[self.index][3] - 1) * 1_000_000)

    def metadata(self):
        title, artist, album, length = TRACKS[self.index]
        return GLib.Variant("a{sv}", {
            "mpris:trackid": GLib.Variant("o", f"/org/atomsk/demo/track{self.index}"),
            "mpris:length": GLib.Variant("x", length * 1_000_000),
            "mpris:artUrl": GLib.Variant("s", COVER),
            "xesam:title": GLib.Variant("s", title),
            "xesam:artist": GLib.Variant("as", [artist]),
            "xesam:album": GLib.Variant("s", album),
        })

    def properties(self, name):
        values = {
            "CanQuit": GLib.Variant("b", False), "CanRaise": GLib.Variant("b", False), "HasTrackList": GLib.Variant("b", False),
            "Identity": GLib.Variant("s", "Atomsk Demo Player"), "SupportedUriSchemes": GLib.Variant("as", []), "SupportedMimeTypes": GLib.Variant("as", []),
            "PlaybackStatus": GLib.Variant("s", "Playing" if self.playing else "Paused"), "Rate": GLib.Variant("d", 1.0), "Metadata": self.metadata(),
            "Volume": GLib.Variant("d", 1.0), "Position": GLib.Variant("x", self.position()), "MinimumRate": GLib.Variant("d", 1.0), "MaximumRate": GLib.Variant("d", 1.0),
            "CanGoNext": GLib.Variant("b", True), "CanGoPrevious": GLib.Variant("b", True), "CanPlay": GLib.Variant("b", True), "CanPause": GLib.Variant("b", True),
            "CanSeek": GLib.Variant("b", False), "CanControl": GLib.Variant("b", True),
        }
        return values.get(name)

    def changed(self, *names):
        payload = GLib.Variant("(sa{sv}as)", ("org.mpris.MediaPlayer2.Player", {name: self.properties(name) for name in names}, []))
        self.connection.emit_signal(None, "/org/mpris/MediaPlayer2", "org.freedesktop.DBus.Properties", "PropertiesChanged", payload)

    def call(self, method):
        if method in ("Next", "Previous"):
            self.index = (self.index + (1 if method == "Next" else -1)) % len(TRACKS)
            self.offset, self.started = 0.0, time.monotonic()
            self.changed("Metadata", "PlaybackStatus")
        elif method in ("Play", "Pause", "PlayPause", "Stop"):
            now = time.monotonic()
            target = {"Play": True, "Pause": False, "Stop": False}.get(method, not self.playing)
            if self.playing:
                self.offset += now - self.started
            self.started, self.playing = now, target
            self.changed("PlaybackStatus")


def main():
    loop = GLib.MainLoop()
    connection = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    player = Player(connection)
    nodes = Gio.DBusNodeInfo.new_for_xml(XML)

    def on_call(connection, sender, path, interface, method, parameters, invocation):
        player.call(method)
        invocation.return_value(None)

    def on_get(connection, sender, path, interface, name):
        return player.properties(name)

    for interface in nodes.interfaces:
        connection.register_object("/org/mpris/MediaPlayer2", interface, on_call, on_get, None)
    Gio.bus_own_name_on_connection(connection, "org.mpris.MediaPlayer2.atomskdemo", Gio.BusNameOwnerFlags.NONE, None, None)
    try:
        loop.run()
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
