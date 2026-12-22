import QtQuick
import ".."

Item {
    id: marquee
    property string text: ""
    property color color: "white"
    property int angle: -90
    property int pixelSize: Design.compactConnectivityTextSize
    readonly property bool scrolling: overflow > 0 && Design.animationScale > 0 && !Design.reducedMotion && visible
    readonly property real naturalLength: Math.ceil(metrics.width) + 2
    readonly property real overflow: Math.max(0, metrics.width - line.width)
    property real offset: 0

    clip: true

    TextMetrics {
        id: metrics
        text: marquee.text
        font.family: Design.fontFamily
        font.pixelSize: marquee.pixelSize
        font.weight: Design.fontWeightMedium
    }

    Item {
        id: line
        width: marquee.height
        height: marquee.width
        anchors.centerIn: parent
        rotation: marquee.angle
        clip: true

        Text {
            anchors.verticalCenter: parent.verticalCenter
            x: marquee.scrolling ? marquee.offset : marquee.overflow > 0 ? 0 : Math.round((line.width - width) / 2)
            width: marquee.scrolling ? metrics.width : line.width
            text: marquee.text
            color: marquee.color
            font.family: Design.fontFamily
            font.pixelSize: marquee.pixelSize
            font.weight: Design.fontWeightMedium
            elide: marquee.scrolling ? Text.ElideNone : Text.ElideRight
            horizontalAlignment: marquee.overflow > 0 ? Text.AlignLeft : Text.AlignHCenter
            renderType: Text.NativeRendering
        }
    }

    SequentialAnimation {
        running: marquee.scrolling
        loops: Animation.Infinite
        onRunningChanged: if (!running) marquee.offset = 0

        PauseAnimation { duration: 1400 }
        NumberAnimation {
            target: marquee
            property: "offset"
            from: 0
            to: -marquee.overflow
            duration: Math.max(600, marquee.overflow * 45 * Design.animationScale)
            easing.type: Easing.Linear
        }
        PauseAnimation { duration: 1400 }
        NumberAnimation { target: marquee; property: "offset"; to: 0; duration: Math.max(200, Design.animationMorph * 2) }
    }
}
