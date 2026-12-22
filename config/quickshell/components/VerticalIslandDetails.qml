import QtQuick
import QtQuick.Layouts
import ".."

Item {
    id: details
    required property var shellScreen
    required property var controller
    required property var theme
    required property var notifications
    readonly property var items: controller.barItems
    readonly property var layout: controller.barLayout
    readonly property bool zoned: controller.barFill
    readonly property bool mediaShown: items.media && controller.mediaPlaying()
    readonly property bool weatherShown: items.weather && controller.weather.temperature !== null
    readonly property var shown: ({
        workspaces: items.workspaces,
        media: mediaShown,
        clock: items.clock,
        weather: weatherShown,
        network: items.network,
        bluetooth: items.bluetooth && controller.system.bluetooth.available,
        battery: items.battery && controller.system.battery.available
    })
    readonly property var itemComponents: ({
        workspaces: workspacesItem,
        media: mediaItem,
        time: timeItem,
        recording: recordingItem,
        dnd: doNotDisturbItem,
        network: networkItem,
        bluetooth: bluetoothItem,
        battery: batteryItem
    })

    function zoneHasContent(zone) {
        if (zone === "center" && (controller.recording || notifications.doNotDisturb)) return true
        for (const slot of Design.barDetailSlots(layout[zone])) {
            if (slot.key === "time" ? (slot.clock && shown.clock || slot.weather && shown.weather) : shown[slot.key]) return true
        }
        return false
    }

    function priorContent(zone) {
        for (const name of Design.barZoneNames) {
            if (name === zone) return false
            if (zoneHasContent(name)) return true
        }
        return false
    }

    Component {
        id: workspacesItem

        WorkspaceStrip {
            readonly property bool shown: details.shown.workspaces
            readonly property real rowHeight: implicitHeight
            shellScreen: details.shellScreen
            theme: details.theme
        }
    }

    Component {
        id: mediaItem

        MediaPanel {
            readonly property bool shown: details.mediaShown
            readonly property real rowHeight: Design.barMediaCardHeight
            anchors.fill: parent
            controller: details.controller
            theme: details.theme
        }
    }

    Component {
        id: timeItem

        Item {
            id: timeRow
            readonly property var slot: parent.slot
            readonly property bool clockShown: slot.clock && details.items.clock
            readonly property bool weatherNow: slot.weather && details.weatherShown
            readonly property bool shown: clockShown || weatherNow
            readonly property real rowHeight: Math.max(clockShown ? timeColumn.height : 0, Design.compactItemHeight)
            width: parent.width
            implicitHeight: rowHeight

            Column {
                id: timeColumn
                visible: timeRow.clockShown
                anchors.verticalCenter: parent.verticalCenter
                spacing: 0

                Text {
                    text: details.controller.formattedDate("HH:mm")
                    color: details.theme.colors.foreground
                    font.family: Design.fontFamily
                    font.pixelSize: Design.fontSizeLg
                    font.weight: Design.fontWeightSemibold
                }

                Text {
                    text: details.controller.formattedDate("ddd, dd MMM")
                    color: details.theme.colors.mutedForeground
                    font.family: Design.fontFamily
                    font.pixelSize: Design.fontSizeXs
                    font.weight: Design.fontWeightMedium
                }
            }

            CompactBarItem {
                visible: timeRow.weatherNow
                anchors.left: timeRow.clockShown ? undefined : parent.left
                anchors.right: timeRow.clockShown ? parent.right : undefined
                anchors.verticalCenter: parent.verticalCenter
                theme: details.theme
                iconName: details.controller.weatherIconName(details.controller.weather.weatherCode)
                label: Math.round(Design.safeNumber(details.controller.weather.temperature, 0)) + "°"
                filled: false
                horizontalPadding: 0
            }
        }
    }

    Component {
        id: networkItem

        CompactBarItem {
            readonly property bool shown: details.shown.network
            readonly property real rowHeight: implicitHeight
            width: parent.width
            theme: details.theme
            iconName: details.controller.networkIconName()
            iconSize: Design.compactConnectivityIconSize
            labelSize: Design.compactConnectivityTextSize
            label: details.controller.networkLabel()
            leading: true
            labelMaximumWidth: Math.max(0, width - Design.compactConnectivityIconSize - Design.compactItemSpacing)
            filled: false
            horizontalPadding: 0
        }
    }

    Component {
        id: bluetoothItem

        CompactBarItem {
            readonly property bool shown: details.shown.bluetooth
            readonly property real rowHeight: implicitHeight
            width: parent.width
            theme: details.theme
            iconName: details.controller.bluetoothIconName()
            iconSize: Design.compactConnectivityIconSize
            labelSize: Design.compactConnectivityTextSize
            label: details.controller.bluetoothExpandedText()
            leading: true
            labelMaximumWidth: Math.max(0, width - Design.compactConnectivityIconSize - Design.compactItemSpacing)
            filled: false
            horizontalPadding: 0
        }
    }

    Component {
        id: batteryItem

        BatteryStatus {
            readonly property bool shown: details.shown.battery
            readonly property real rowHeight: implicitHeight
            width: parent.width
            theme: details.theme
            controller: details.controller
            showPercentage: true
            leading: true
            filled: false
            horizontalPadding: 0
        }
    }

    Component {
        id: recordingItem

        Row {
            readonly property bool shown: details.controller.recording
            readonly property real rowHeight: Design.compactItemHeight
            spacing: Design.spacingSm

            Rectangle {
                anchors.verticalCenter: parent.verticalCenter
                width: Design.recordingDotCompactSize
                height: Design.recordingDotCompactSize
                radius: width / 2
                color: details.theme.colors.error
            }

            Text {
                anchors.verticalCenter: parent.verticalCenter
                text: details.controller.recordingElapsedText()
                color: details.theme.colors.foreground
                font.family: Design.fontFamily
                font.pixelSize: Design.fontSizeSm
                font.weight: Design.fontWeightSemibold
            }
        }
    }

    Component {
        id: doNotDisturbItem

        DndIndicator {
            readonly property real rowHeight: implicitHeight
            width: parent.width
            theme: details.theme
            notifications: details.notifications
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: Design.spacingMd
        anchors.rightMargin: Design.spacingMd
        anchors.topMargin: Design.spacingLg
        anchors.bottomMargin: Design.spacingLg
        spacing: Design.spacingSm

        Item {
            Layout.fillHeight: true
            visible: !details.zoned
        }

        BarDetailsZone { host: details; zone: "start" }

        Item {
            Layout.fillHeight: true
            visible: details.zoned
        }

        BarDetailsZone { host: details; zone: "center" }

        Item {
            Layout.fillHeight: true
            visible: details.zoned
        }

        BarDetailsZone { host: details; zone: "end" }

        Item {
            Layout.fillHeight: true
            visible: !details.zoned
        }
    }
}
