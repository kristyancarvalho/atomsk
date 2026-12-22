import QtQuick
import QtQuick.Layouts
import ".."

ColumnLayout {
    id: zoneColumn
    required property var host
    required property string zone
    readonly property var slots: Design.barDetailSlots(host.layout[zone])
    Layout.fillWidth: true
    visible: host.zoneHasContent(zone)
    spacing: Design.spacingSm

    Rectangle {
        visible: !host.zoned && host.priorContent(zoneColumn.zone)
        Layout.fillWidth: true
        Layout.preferredHeight: 1
        color: host.theme.colors.mutedForeground
        opacity: .25
    }

    Loader {
        active: zoneColumn.zone === "center"
        sourceComponent: host.itemComponents.recording
        visible: item ? item.shown : false
        Layout.preferredHeight: item ? item.rowHeight : 0
    }

    Loader {
        active: zoneColumn.zone === "center"
        sourceComponent: host.itemComponents.dnd
        visible: item ? item.shown : false
        Layout.fillWidth: true
        Layout.preferredHeight: item ? item.rowHeight : 0
    }

    Repeater {
        model: zoneColumn.slots

        Loader {
            id: slotLoader
            required property var modelData
            readonly property var slot: modelData
            sourceComponent: host.itemComponents[modelData.key]
            visible: item ? item.shown : false
            Layout.fillWidth: modelData.key !== "workspaces"
            Layout.preferredWidth: modelData.key === "workspaces" && item ? item.implicitWidth : -1
            Layout.preferredHeight: item ? item.rowHeight : 0
            Layout.alignment: Qt.AlignLeft | Qt.AlignVCenter
        }
    }
}
