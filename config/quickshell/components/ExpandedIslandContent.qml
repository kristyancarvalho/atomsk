import QtQuick
import QtQuick.Layouts
import ".."

Item {
    id: island
    required property var shellScreen
    required property var controller
    required property var theme
    required property var notifications
    property bool fill: false
    property real morphWidth: 0
    readonly property var items: controller.barItems
    readonly property var layout: controller.barLayout
    readonly property bool mediaShown: items.media && controller.mediaAvailable()
    readonly property bool mediaStage: mediaShown && !controller.recording
    readonly property var itemComponents: ({
        workspaces: workspacesItem,
        clock: clockItem,
        weather: weatherItem,
        network: networkItem,
        bluetooth: bluetoothItem,
        battery: batteryItem
    })

    Component {
        id: workspacesItem

        WorkspaceStrip {
            readonly property bool shown: island.items.workspaces
            shellScreen: island.shellScreen
            theme: island.theme
        }
    }

    Component {
        id: mediaItem

        MediaStrip {
            readonly property bool shown: island.mediaStage
            anchors.fill: parent
            controller: island.controller
            theme: island.theme
        }
    }

    Component {
        id: clockItem

        Column {
            readonly property bool shown: island.items.clock

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: island.controller.formattedDate("HH:mm")
                color: island.theme.colors.foreground
                font.family: Design.fontFamily
                font.pixelSize: Design.fontSizeLg
                font.weight: Design.fontWeightSemibold
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: island.controller.formattedDate("ddd, dd MMM")
                color: island.theme.colors.mutedForeground
                font.family: Design.fontFamily
                font.pixelSize: Design.fontSizeXs
            }
        }
    }

    Component {
        id: weatherItem

        CompactBarItem {
            readonly property bool shown: island.items.weather && island.controller.weather.temperature !== null
            theme: island.theme
            iconName: island.controller.weatherIconName(island.controller.weather.weatherCode)
            label: Math.round(Design.safeNumber(island.controller.weather.temperature, 0)) + "°"
            iconOnly: island.morphWidth < 720
            labelMaximumWidth: 48
            filled: false
        }
    }

    Component {
        id: networkItem

        CompactBarItem {
            readonly property bool shown: island.items.network
            theme: island.theme
            iconName: island.controller.networkIconName()
            iconSize: Design.compactConnectivityIconSize
            labelSize: Design.compactConnectivityTextSize
            label: island.controller.networkLabel()
            iconOnly: island.morphWidth < 760
            labelMaximumWidth: 110
            filled: false
        }
    }

    Component {
        id: bluetoothItem

        CompactBarItem {
            readonly property bool shown: island.items.bluetooth && island.controller.system.bluetooth.available
            theme: island.theme
            iconName: island.controller.bluetoothIconName()
            iconSize: Design.compactConnectivityIconSize
            labelSize: Design.compactConnectivityTextSize
            label: island.controller.bluetoothExpandedText()
            iconOnly: island.morphWidth < 840
            labelMaximumWidth: 130
            filled: false
        }
    }

    Component {
        id: batteryItem

        BatteryStatus {
            readonly property bool shown: island.items.battery && island.controller.system.battery.available
            theme: island.theme
            controller: island.controller
            showPercentage: island.morphWidth >= 800
            labelMaximumWidth: 105
            filled: false
        }
    }

    Component {
        id: doNotDisturbItem

        DndIndicator {
            theme: island.theme
            notifications: island.notifications
        }
    }

    Component {
        id: recordingItem

        RowLayout {
            readonly property bool shown: island.controller.recording
            spacing: Design.spacingSm

            Rectangle {
                Layout.alignment: Qt.AlignVCenter
                color: island.theme.colors.error
                implicitWidth: 7
                implicitHeight: 7
                radius: 3.5
            }

            Text {
                Layout.alignment: Qt.AlignVCenter
                text: island.controller.recordingElapsedText()
                color: island.theme.colors.foreground
                font.family: Design.fontFamily
                font.pixelSize: Design.fontSizeSm
                font.weight: Design.fontWeightSemibold
            }

            ShellButton {
                Layout.alignment: Qt.AlignVCenter
                theme: island.theme
                text: I18n.tr("common.stop")
                iconName: "close"
                compact: true
                warning: true
                onClicked: island.controller.stopRecording()
            }
        }
    }

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: Design.spacingLg
        anchors.rightMargin: Design.spacingLg
        spacing: Design.spacingSm

        Repeater {
            model: Design.barZoneNames

            Item {
                id: zoneItem
                required property string modelData
                readonly property string zone: modelData
                readonly property var names: island.layout[zone]
                readonly property bool elastic: zone === "center"
                property real clockRoom: 0
                readonly property real stageWidth: 410 + (elastic && island.mediaStage ? clockRoom : 0)
                Layout.fillWidth: elastic ? !island.fill : island.fill
                Layout.preferredWidth: elastic ? (island.fill ? stageWidth : -1) : (island.fill ? 1 : zoneRow.implicitWidth)
                Layout.minimumWidth: elastic ? 80 : 0
                Layout.maximumWidth: elastic ? stageWidth : Number.POSITIVE_INFINITY
                Layout.preferredHeight: 60
                clip: elastic

                RowLayout {
                    id: zoneRow
                    anchors.top: parent.top
                    anchors.bottom: parent.bottom
                    anchors.left: zoneItem.zone === "start" || zoneItem.elastic && island.mediaStage ? parent.left : undefined
                    anchors.right: zoneItem.zone === "end" || zoneItem.elastic && island.mediaStage ? parent.right : undefined
                    anchors.horizontalCenter: zoneItem.elastic && !island.mediaStage ? parent.horizontalCenter : undefined
                    spacing: Design.compactItemSpacing

                    Loader {
                        active: zoneItem.zone === "center"
                        sourceComponent: doNotDisturbItem
                        visible: item ? item.shown : false
                        Layout.preferredWidth: item ? item.implicitWidth : 0
                        Layout.preferredHeight: item ? item.implicitHeight : 0
                        Layout.alignment: Qt.AlignVCenter
                    }

                    Loader {
                        active: zoneItem.zone === "center"
                        sourceComponent: recordingItem
                        visible: item ? item.shown : false
                        Layout.preferredWidth: item ? item.implicitWidth : 0
                        Layout.preferredHeight: item ? item.implicitHeight : 0
                        Layout.alignment: Qt.AlignVCenter
                    }

                    Loader {
                        active: zoneItem.elastic
                        sourceComponent: mediaItem
                        visible: item ? item.shown : false
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                    }

                    Repeater {
                        model: zoneItem.names

                        Loader {
                            required property string modelData
                            sourceComponent: island.itemComponents[modelData]
                            readonly property real room: modelData === "clock" && item && item.shown ? item.implicitWidth + zoneRow.spacing : 0
                            onRoomChanged: if (modelData === "clock") zoneItem.clockRoom = room
                            visible: item ? item.shown && !(zoneItem.elastic && modelData === "clock" && island.controller.recording) : false
                            Layout.preferredWidth: item ? item.implicitWidth : 0
                            Layout.preferredHeight: item ? item.implicitHeight : 0
                            Layout.alignment: Qt.AlignVCenter
                        }
                    }
                }
            }
        }
    }
}
