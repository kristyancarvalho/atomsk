import isolation
import importlib.util
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
QML_ROOT = ROOT / "config/quickshell"


class BarLayoutTests(unittest.TestCase):
    def read(self, relative):
        return (QML_ROOT / relative).read_text(encoding="utf-8")

    def test_reserved_space_follows_the_configured_edge(self):
        island = self.read("panels/Island.qml")
        for edge in ("top", "bottom", "left", "right"):
            self.assertIn(f'anchors.{edge}: edge === "{edge}"', island)
        self.assertIn("Design.barThickness(controller.config.shell)", island)

    def test_window_gap_matches_the_bar_edge_gap(self):
        design = self.read("Design.qml")
        self.assertIn("barMargin(shellConfig) - Math.max(0, Math.round(safeNumber(windowOuterGap, 0)))", design)
        controller = self.read("ShellController.qml")
        self.assertIn("onWindowOuterGapChanged: Design.windowOuterGap = windowOuterGap", controller)
        self.assertNotIn("reserveGap", design + controller)

    def test_emoji_picker_width_fits_whole_columns(self):
        overlay = self.read("panels/MorphOverlay.qml")
        self.assertIn("width = columns * Design.emojiCellSize + 2 * Design.spacingLg", overlay)

    def test_weather_stays_left_without_a_clock_beside_it(self):
        details = self.read("components/VerticalIslandDetails.qml")
        self.assertIn("anchors.left: timeRow.clockShown ? undefined : parent.left", details)
        self.assertIn("anchors.right: timeRow.clockShown ? parent.right : undefined", details)

    def test_side_bar_workspaces_are_centered_inside_a_wrapper(self):
        source = self.read("components/VerticalIslandContent.qml")
        start = source.index("id: workspacesItem")
        block = source[start:source.index("Component {", start)]
        self.assertIn("implicitWidth: strip.implicitWidth", block)
        self.assertIn("anchors.horizontalCenter: parent.horizontalCenter", block)
        self.assertNotIn("x: Math.round", block)

    def test_floating_windows_use_bar_insets(self):
        for relative in ("osd/OsdWindow.qml", "panels/NotificationPopup.qml", "widgets/DesktopWidgets.qml"):
            with self.subTest(relative=relative):
                source = self.read(relative)
                self.assertIn("Design.barInsets(", source)
                self.assertNotIn("compactReservedHeight", source)

    def test_morph_surface_is_positioned_without_conditional_anchors(self):
        overlay = self.read("panels/MorphOverlay.qml")
        surface = overlay[overlay.index("id: morphSurface"):overlay.index("z: 1")]
        self.assertNotRegex(surface, r"anchors\.(top|bottom|left|right)\b")
        self.assertIn("x: window.glassLeft", surface)
        self.assertIn("y: window.glassTop", surface)

    def test_panel_shadow_mirrors_the_overlay_window(self):
        shadow = self.read("panels/PanelShadow.qml")
        for name in ("anchorTop", "anchorBottom", "anchorLeft", "anchorRight"):
            self.assertIn(f"overlay.{name}", shadow)
        self.assertIn("overlay.surfaceItem.x", shadow)

    def test_full_width_bar_has_square_corners_and_no_margin(self):
        design = self.read("Design.qml")
        self.assertRegex(design, r"function barRadius\(shellConfig\) \{\s*return barConfig\(shellConfig\)\.fill \? 0 :")
        self.assertRegex(design, r"function barMargin\(shellConfig\) \{\s*return barConfig\(shellConfig\)\.fill \? 0 :")

    def test_vertical_bar_uses_an_icon_column_that_expands_with_labels_on_hover(self):
        overlay = self.read("panels/MorphOverlay.qml")
        self.assertIn("window.vertical ? verticalExpanded : expanded", overlay)
        self.assertIn("window.vertical ? verticalCompact : compactContent", overlay)
        self.assertIn("width = Design.barExpandedThickness", overlay)
        content = self.read("components/VerticalIslandContent.qml")
        self.assertNotIn("label:", content)
        self.assertEqual(content.count("iconOnly: true"), 4)
        details = self.read("components/VerticalIslandDetails.qml")
        for label in ("networkLabel()", "bluetoothExpandedText()", "showPercentage: true", "formattedDate(\"ddd, dd MMM\")"):
            self.assertIn(label, details)

    def test_menus_have_transposed_variants_for_side_bars(self):
        overlay = self.read("panels/MorphOverlay.qml")
        for panel in ("PowerMenu", "WindowSwitcher", "RecordingSelector"):
            self.assertIn(f"{panel} {{ controller: window.controller; theme: window.theme; vertical: window.vertical }}", overlay)
            self.assertIn("property bool vertical: false", self.read(f"panels/{panel}.qml"))
        self.assertIn("orientation: panel.vertical ? ListView.Vertical : ListView.Horizontal", self.read("panels/WindowSwitcher.qml"))
        self.assertIn("columns: panel.vertical ? 1 : 2", self.read("panels/RecordingSelector.qml"))
        self.assertIn("readonly property int columns: vertical ? 1 : 3", self.read("panels/PowerMenu.qml"))

    def test_every_bar_element_can_be_hidden_in_every_bar_variant(self):
        names = ("workspaces", "media", "clock", "weather", "network", "bluetooth", "battery")
        design = self.read("Design.qml")
        for name in names:
            self.assertIn(f'"{name}"', design)
        for relative, prefix in (
            ("components/CompactIslandContent.qml", "compact.items."),
            ("components/VerticalIslandContent.qml", "bar.items."),
            ("components/VerticalIslandDetails.qml", "items."),
            ("components/ExpandedIslandContent.qml", "island.items."),
        ):
            source = self.read(relative)
            for name in names:
                if relative.endswith("ExpandedIslandContent.qml") and name == "media":
                    continue
                if relative.endswith("VerticalIslandDetails.qml") and name == "media":
                    continue
                with self.subTest(relative=relative, name=name):
                    self.assertIn(prefix + name, source)
        overlay = self.read("panels/MorphOverlay.qml")
        self.assertIn("barItems.media && controller.mediaAvailable()", overlay)
        self.assertIn("readonly property bool shown: island.items.clock", self.read("components/ExpandedIslandContent.qml"))

    def test_every_bar_layout_renders_its_elements_by_zone(self):
        for relative in ("components/CompactIslandContent.qml", "components/ExpandedIslandContent.qml", "components/VerticalIslandContent.qml", "components/VerticalIslandDetails.qml"):
            source = self.read(relative)
            with self.subTest(relative=relative):
                self.assertIn("controller.barLayout", source)
                self.assertIn("itemComponents", source)
                self.assertIn("Loader {", self.read("components/BarDetailsZone.qml") if relative.endswith("VerticalIslandDetails.qml") else source)
        for zone in ("start", "center", "end"):
            self.assertIn(f"model: compact.layout.{zone}", self.read("components/CompactIslandContent.qml"))
            self.assertIn(f"model: bar.layout.{zone}", self.read("components/VerticalIslandContent.qml"))
        self.assertIn("model: Design.barZoneNames", self.read("components/ExpandedIslandContent.qml"))
        details = self.read("components/VerticalIslandDetails.qml")
        for zone in ("start", "center", "end"):
            self.assertIn(f'BarDetailsZone {{ host: details; zone: "{zone}" }}', details)
        self.assertIn("Design.barDetailRows(controller.barLayout", self.read("panels/MorphOverlay.qml"))

    def test_lock_prompt_follows_the_bar_and_lands_on_it(self):
        lock = self.read("lockscreen/LockPanel.qml")
        for name in ("controller.barEdge", "controller.barAlign", "controller.barFill", "controller.barVertical", "Design.barThickness(shellConfig)", "Design.barLength(shellConfig"):
            self.assertIn(name, lock)
        self.assertNotIn("anchors.top", lock.split("ListModel")[0])
        self.assertIn("width: restWidth + (finalWidth - restWidth) * progress", lock)
        self.assertIn("height: restHeight + (finalHeight - restHeight) * progress", lock)
        surface = self.read("lockscreen/LockSurface.qml")
        self.assertIn("screenHeight: root.height", surface)
        self.assertEqual(surface.count("surface.insets."), 5)
        config = self.read("lockscreen.qml")
        self.assertIn("bar: controller.barFromShell(incoming)", config)
        self.assertIn("controller.applyBarPresets(parsed)", config)
        self.assertIn("controller.syncAnimation()", config)

    def test_settings_panel_offers_every_bar_element_and_desktop_widget(self):
        panel = self.read("panels/SettingsPanel.qml")
        for name in ("workspaces", "media", "clock", "weather", "network", "bluetooth", "battery"):
            self.assertIn(f'{{ name: "{name}", label: I18n.tr("settings.item', panel)
        for name in ("clock", "weather", "media", "system", "network", "storage", "sensors", "uptime", "services", "tasks", "processes"):
            self.assertRegex(panel, rf'\{{ name: "{name}", label: I18n\.tr\("(settings\.widget|widgets\.)')
        for call in ("setBarEdge", "setBarAlign", "setBarFill", "setBarLength", "setBarThickness", "setBarItem", "setWidgetEnabled", "setAllWidgets"):
            self.assertIn(f"controller.{call}(", panel)
        self.assertEqual(panel.count("controller.resetAllSettings()"), 1)
        self.assertNotIn("resetThemeSettings", panel)
        self.assertNotIn("resetBar", panel)
        self.assertLess(panel.index("resetAllSettings"), panel.index("settings.sectionTheme"))
        controller = self.read("ShellController.qml")
        self.assertIn('"settings", "reset"', controller)
        self.assertIn("readonly property bool allWidgetsEnabled: widgetNames.every(name => widgetEnabled(name))", controller)
        self.assertIn('"widgets", enabled ? "enable" : "disable", "--all"', controller)

    def test_settings_controls_use_distinct_icons_within_each_card(self):
        panel = self.read("panels/SettingsPanel.qml")
        cards = panel.split("SettingCard {")[1:]
        self.assertEqual(len(cards), 7)
        for card in cards[1:]:
            icons = re.findall(r'iconName: "([A-Za-z0-9]+)"', card)
            with self.subTest(card=card[:80]):
                self.assertEqual(len(icons), len(set(icons)), icons)
        for name in ("barItemEntries", "widgetEntries"):
            block = panel[panel.index(f"readonly property var {name}"):]
            block = block[:block.index("\n    ]")]
            icons = re.findall(r'icon: "([A-Za-z0-9]+)"', block)
            self.assertEqual(len(icons), len(set(icons)), (name, icons))

    def test_full_width_hover_spreads_content_to_both_ends(self):
        overlay = self.read("panels/MorphOverlay.qml")
        expanded = self.read("components/ExpandedIslandContent.qml")
        self.assertIn("Layout.fillWidth: elastic ? !island.fill : island.fill", expanded)
        self.assertIn("Layout.preferredWidth: elastic ? (island.fill ? stageWidth : -1)", expanded)
        self.assertIn("readonly property real stageWidth: 410 + (elastic && island.mediaStage ? clockRoom : 0)", expanded)
        self.assertNotIn("island.mediaStage || island.controller.recording", expanded)
        self.assertIn('zoneItem.zone === "end" || zoneItem.elastic && island.mediaStage ? parent.right : undefined', expanded)
        self.assertIn("height = fill ? compactHeight : Math.min(compactHeight, detailsHeight())", overlay)
        details = self.read("components/VerticalIslandDetails.qml")
        self.assertIn("readonly property bool zoned: controller.barFill", details)
        self.assertEqual(details.count("Layout.fillHeight: true"), 4)

    def test_the_widget_board_draws_its_cards_from_the_column_layout(self):
        board = self.read("widgets/WidgetBoard.qml")
        self.assertIn("Design.widgetColumnSlots(controller.widgetColumns[0])", board)
        self.assertIn("Design.widgetColumnSlots(controller.widgetColumns[1])", board)
        self.assertEqual(board.count("model: board.columnSlots["), 2)
        for key in ("time", "system", "network", "storage", "uptime", "sensors", "services", "tasks", "processes", "media"):
            self.assertIn(f"{key}: ", board[board.index("cardComponents"):board.index("cardComponents") + 400])
        controller = self.read("ShellController.qml")
        for token in ("function moveWidget(name, column, index)", '"widgets", "move", name, "--column"', "Design.defaultWidgetColumns"):
            self.assertIn(token, controller)

    def test_settings_reorders_the_bar_and_the_widgets_by_dragging(self):
        panel = self.read("panels/SettingsPanel.qml")
        self.assertEqual(panel.count("ReorderChips {"), 2)
        for token in ("panel.controller.moveBarItem(name, zone, index)", "panel.controller.moveWidget(name, Number(zone), index)", "controller.barLayout.start", "controller.widgetColumns[0]", "settings.reorderHint"):
            self.assertIn(token, panel)
        chips = self.read("components/ReorderChips.qml")
        for token in ("DragHandler {", "signal moved(string name, string zoneId, int index)", "Qt.AltModifier"):
            self.assertIn(token, chips)

    def test_animation_packs_reach_the_shell(self):
        design = self.read("Design.qml")
        for token in ("property int easingEnter", "property int easingPanelMorph", "property real panelMorphOvershoot", "property real cardOvershoot", "function applyAnimationPack(pack)"):
            self.assertIn(token, design)
        table = re.search(r"readonly property var easingTypes: \(\{(.*?)\}\)", design, re.S).group(1)
        allowed = importlib.util.spec_from_file_location("atomsk_pack_appearance", ROOT / "scripts/theme/hyprland_appearance.py")
        module = importlib.util.module_from_spec(allowed)
        allowed.loader.exec_module(module)
        self.assertEqual(re.findall(r"(\w+): Easing\.\1\b", table), list(module.SHELL_EASINGS))
        controller = self.read("ShellController.qml")
        for token in ("function setAnimationPack(id)", "Design.applyAnimationPack(", '"animations", "pack", "set", id', 'animationPack: "atomsk"'):
            self.assertIn(token, controller)
        self.assertNotIn("animationNormal", controller)
        for name in ("shell.qml", "lockscreen.qml"):
            with self.subTest(name=name):
                self.assertIn("animationPack: Design.safeText(", self.read(name))
        overlay = self.read("panels/MorphOverlay.qml")
        self.assertIn('Design.morphStyle === "fade"', overlay)
        self.assertIn("Design.animationMorph", overlay)
        self.assertNotIn("animationNormal", overlay)
        self.assertIn("Design.cardOvershoot", self.read("components/DesktopCard.qml"))
        presets = json.loads((ROOT / "config/theme/presets.json").read_text(encoding="utf-8"))
        order = re.search(r"animationPackOrder: \[(.*?)\]", self.read("panels/SettingsPanel.qml")).group(1)
        self.assertEqual(re.findall(r'"(\w+)"', order), [pack["id"] for pack in presets["animationPacks"]])

    def test_settings_panel_exposes_gaps_borders_animations_and_bar_margin(self):
        panel = self.read("panels/SettingsPanel.qml")
        for call in ("setGapsPreset", "setBorderPreset", "setAnimationPack", "setAnimationPreset", "setWindowAnimations", "setBarMargin"):
            self.assertIn(f"controller.{call}(", panel)
        controller = self.read("ShellController.qml")
        for command in ('"gaps", "set"', '"borders", "set"', '"animations", "speed", "set"', '"animations", "windows", "set"', '["margin", "set"'):
            self.assertIn(command, controller)
        self.assertIn("Design.animationScale = validPresetValues(scales, 0) ? scales[animationPreset] : 1", controller)
        design = self.read("Design.qml")
        self.assertIn("Math.round(animationFastBase * animationScale)", design)
        self.assertIn("function barEdgeMargin(shellConfig)", design)

    def test_full_width_surfaces_are_square_on_the_edge_and_replace_the_bar(self):
        overlay = self.read("panels/MorphOverlay.qml")
        self.assertIn("function cornerRadius(corner)", overlay)
        for corner in ("topLeftRadius", "topRightRadius", "bottomLeftRadius", "bottomRightRadius"):
            self.assertIn(corner, overlay)
        self.assertNotIn("barStrip", overlay)
        self.assertIn("mask: Region { item: morphSurface }", overlay)

    def test_fill_label_depends_on_the_bar_orientation(self):
        panel = self.read("panels/SettingsPanel.qml")
        self.assertIn('panel.vertical ? I18n.tr("settings.barFillVertical") : I18n.tr("settings.barFill")', panel)

    def test_lock_prompt_has_the_same_orientation_as_the_bar(self):
        lock = self.read("lockscreen/LockPanel.qml")
        self.assertIn("readonly property real restWidth: vertical ? thickness : restLength", lock)
        self.assertIn("readonly property real restHeight: vertical ? restLength : thickness", lock)
        self.assertIn("id: verticalContent", lock)
        surface = self.read("lockscreen/LockSurface.qml")
        self.assertIn("LockStatusChip {", surface)
        self.assertIn("panel: lockPanel", surface)

    def test_collapsed_side_bar_shows_the_rotated_media_title(self):
        content = self.read("components/VerticalIslandContent.qml")
        self.assertIn("RotatedMarquee {", content)
        self.assertIn('angle: bar.controller.barEdge === "right" ? 90 : -90', content)
        self.assertIn("bar.controller.mediaArtist() + \" — \" + bar.controller.mediaTitle()", content)
        self.assertIn("Math.min(mediaTitle.textRoom, naturalLength)", content)
        marquee = self.read("components/RotatedMarquee.qml")
        self.assertIn("readonly property real naturalLength", marquee)
        self.assertIn("rotation: marquee.angle", marquee)
        self.assertIn("!Design.reducedMotion", marquee)
        self.assertIn("Design.animationScale > 0", marquee)

    def test_collapsed_side_bar_places_media_under_the_workspaces_and_shows_celsius(self):
        content = self.read("components/VerticalIslandContent.qml")
        self.assertIn("topGroup.y + topGroup.height + bar.itemSpacing * 2", content)
        self.assertIn("readonly property real room: (bar.mediaAtEnd ? bottomGroup.y : centerGroup.y) - bar.itemSpacing * 2 - y", content)
        self.assertIn('+ "°C"', content)

    def test_vertical_switcher_rows_center_their_content(self):
        switcher = self.read("panels/WindowSwitcher.qml")
        self.assertIn("y: panel.vertical ? Math.round((parent.height - implicitHeight) / 2) : 12", switcher)
        self.assertNotIn("anchors.margins: 12\n                    columns", switcher)

    def test_side_bar_media_shows_only_while_playing(self):
        for relative in ("components/VerticalIslandContent.qml", "components/VerticalIslandDetails.qml"):
            with self.subTest(relative=relative):
                self.assertIn("controller.mediaPlaying()", self.read(relative))
        self.assertIn("mediaPlayer.isPlaying === true", self.read("ShellController.qml"))
        self.assertIn("Math.min(compactHeight, detailsHeight())", self.read("panels/MorphOverlay.qml"))

if __name__ == "__main__":
    unittest.main()
