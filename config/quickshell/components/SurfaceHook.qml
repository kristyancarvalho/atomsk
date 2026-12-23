import QtQuick

Item {
    id: hook
    property string corner: "tl"
    property real radius: 0
    property color color: "black"
    readonly property real holeX: corner === "tl" || corner === "bl" ? radius : 0
    readonly property real holeY: corner === "tl" || corner === "tr" ? radius : 0
    width: radius
    height: radius
    clip: true

    Rectangle {
        x: hook.holeX - hook.radius * 2
        y: hook.holeY - hook.radius * 2
        width: hook.radius * 4
        height: hook.radius * 4
        radius: hook.radius * 2
        color: "transparent"
        border.width: hook.radius
        border.color: hook.color
        antialiasing: true
    }
}
