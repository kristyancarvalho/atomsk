import QtQuick
import "../components"
import ".."

Glass {
    id: chip
    required property var panel
    readonly property bool wanted: panel.vertical && panel.revealed && panel.statusText.length > 0 && panel.session.secretLength === 0
    readonly property real gap: Design.spacingSm

    x: panel.edge === "left" ? panel.x + panel.width + gap : panel.x - width - gap
    y: Math.round(panel.y + Design.spacingSm)
    width: label.implicitWidth + Design.compactPillPadding * 2
    height: Design.compactItemHeight + Design.spacingSm
    radius: Design.radiusDefault
    surfaceOpacity: panel.shellConfig.surfaceOpacity
    theme: panel.theme
    opacity: wanted ? 1 - panel.session.morphProgress : 0
    visible: opacity > 0

    Behavior on opacity { NumberAnimation { duration: 170; easing.type: Easing.OutCubic } }

    CompactBarLabel {
        id: label
        anchors.centerIn: parent
        text: chip.panel.statusText
        color: chip.panel.failed ? chip.panel.theme.colors.error : chip.panel.session.authenticating ? chip.panel.theme.colors.accent : chip.panel.theme.colors.mutedForeground
    }
}
