import QtQuick
import QtTest
import "harness"

TestCase {
    id: test
    name: "ReorderChips"
    width: 520
    height: 460
    visible: true
    when: windowShown

    property var theme: ({ colors: new Proxy({}, { get: () => "#444444" }) })
    property var layout: [
        { id: "start", label: "Start", names: ["a", "b", "c"] },
        { id: "end", label: "End", names: ["d"] },
        { id: "empty", label: "Empty", names: [] }
    ]
    property var movedLog: []
    property var toggledLog: []

    Flickable {
        id: scroller
        width: 520
        height: 460
        contentWidth: 520
        contentHeight: 900
        clip: true

    ReorderChips {
        id: chips
        width: 480
        theme: test.theme
        zones: test.layout
        entries: ({ a: { label: "Alpha", icon: "" }, b: { label: "Bravo", icon: "" }, c: { label: "Charlie", icon: "" }, d: { label: "Delta", icon: "" } })
        onMoved: (name, zone, index) => test.movedLog.push([name, zone, index])
        onToggled: name => test.toggledLog.push(name)
    }
    }

    function init() {
        movedLog = []
        toggledLog = []
    }

    function center(name) {
        const slot = chips.slotFor(name)
        verify(slot !== null, name)
        return slot.mapToItem(chips, slot.width / 2, slot.height / 2)
    }

    function drag(name, target) {
        const start = center(name)
        mousePress(chips, start.x, start.y)
        const steps = Math.max(12, Math.ceil(Math.hypot(target.x - start.x, target.y - start.y) / 3))
        for (let step = 1; step <= steps; step++) mouseMove(chips, start.x + (target.x - start.x) * step / steps, start.y + (target.y - start.y) * step / steps, -1, Qt.LeftButton)
        mouseRelease(chips, target.x, target.y)
    }

    function test_a_click_toggles_without_moving() {
        const spot = center("b")
        mouseClick(chips, spot.x, spot.y)
        compare(toggledLog, ["b"])
        compare(movedLog.length, 0)
    }

    function test_dragging_inside_a_zone_reorders() {
        const last = center("c")
        drag("a", Qt.point(last.x + 40, last.y))
        compare(movedLog.length, 1)
        compare(movedLog[0], ["a", "start", 2])
        compare(toggledLog.length, 0)
        compare(chips.dragName, "")
    }

    function test_dragging_to_the_front_of_a_zone() {
        const first = center("a")
        drag("c", Qt.point(first.x - 30, first.y))
        compare(movedLog[0], ["c", "start", 0])
    }

    function test_dragging_between_zones() {
        const spot = center("d")
        drag("b", Qt.point(spot.x - 20, spot.y))
        compare(movedLog[0], ["b", "end", 0])
    }

    function test_a_vertical_drag_moves_the_chip_and_does_not_scroll() {
        const spot = center("d")
        drag("a", Qt.point(spot.x - 20, spot.y + 4))
        compare(movedLog[0], ["a", "end", 0])
        compare(scroller.contentY, 0)
    }

    function test_dragging_into_an_empty_zone() {
        const slot = chips.slotFor("a")
        const body = chips.mapFromItem(slot, 0, 0)
        const target = Qt.point(60, chips.height - 20)
        drag("a", target)
        compare(movedLog.length, 1)
        compare(movedLog[0], ["a", "empty", 0])
    }

    function test_alt_arrows_move_the_focused_chip() {
        chips.slotFor("b").chipItem.forceActiveFocus()
        keyClick(Qt.Key_Right, Qt.AltModifier)
        compare(movedLog[0], ["b", "start", 2])
        keyClick(Qt.Key_Down, Qt.AltModifier)
        compare(movedLog[1], ["b", "end", 1])
        keyClick(Qt.Key_Up, Qt.AltModifier)
        compare(movedLog.length, 2)
        chips.slotFor("a").chipItem.forceActiveFocus()
        keyClick(Qt.Key_Left, Qt.AltModifier)
        compare(movedLog.length, 2)
        keyClick(Qt.Key_Space)
        compare(toggledLog, ["a"])
    }
}
