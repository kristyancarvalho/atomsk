import QtQuick
import QtQuick.Layouts
import ".."

Item {
    id: compact
    required property var shellScreen
    required property var controller
    required property var theme
    required property var notifications
    readonly property var items: controller.barItems
    readonly property var layout: controller.barLayout
    function endMediaRoom() {
        let others = 0
        let count = 0
        for (let index = 0; index < endRepeater.count; index++) {
            const slot = endRepeater.itemAt(index)
            if (slot && slot.visible && slot.modelData !== "media") {
                others += slot.width
                count++
            }
        }
        const side = (width - Design.compactHorizontalPadding * 2 - centerGroup.width) / 2 - Design.compactGroupSpacing
        return side - others - count * Design.compactItemSpacing - Design.compactIconSize - Design.compactItemSpacing - Design.compactPlainPadding * 2 - 2
    }

    readonly property var itemComponents: ({
        workspaces: workspacesItem,
        media: mediaItem,
        clock: clockItem,
        weather: weatherItem,
        network: networkItem,
        bluetooth: bluetoothItem,
        battery: batteryItem
    })

    Component {
        id: workspacesItem

        WorkspaceStrip {
            readonly property bool shown: compact.items.workspaces
            shellScreen: compact.shellScreen
            theme: compact.theme
        }
    }

    Component {
        id: mediaItem

        CompactBarItem {
            readonly property bool shown: compact.items.media && compact.controller.mediaAvailable()
            readonly property bool stretch: parent && parent.stretch === true
            width: stretch ? parent.width : implicitWidth
            leading: stretch
            theme: compact.theme
            iconName: "media"
            label: compact.controller.mediaArtist() + " — " + compact.controller.mediaTitle()
            labelMaximumWidth: stretch ? Math.max(0, Math.min(210, width - Design.compactIconSize - Design.compactItemSpacing - horizontalPadding * 2 - 2)) : Math.max(0, Math.min(210, compact.endMediaRoom()))
            filled: false
            horizontalPadding: Design.compactPlainPadding
        }
    }

    Component {
        id: clockItem

        CompactBarItem {
            readonly property bool shown: compact.items.clock
            theme: compact.theme
            filled: false
            label: compact.controller.formattedDate("HH:mm")
            horizontalPadding: Design.compactPlainPadding
            labelWeight: Design.fontWeightSemibold
        }
    }

    Component {
        id: weatherItem

        CompactBarItem {
            readonly property bool shown: compact.items.weather && compact.controller.weather.temperature !== null
            theme: compact.theme
            iconName: compact.controller.weatherIconName(compact.controller.weather.weatherCode)
            label: Math.round(Design.safeNumber(compact.controller.weather.temperature, 0)) + "°"
            filled: false
            horizontalPadding: Design.compactPlainPadding
        }
    }

    Component {
        id: networkItem

        CompactBarItem {
            readonly property bool shown: compact.items.network
            theme: compact.theme
            iconName: compact.controller.networkIconName()
            iconSize: Design.compactConnectivityIconSize
            labelSize: Design.compactConnectivityTextSize
            label: compact.controller.networkLabel()
            filled: false
            horizontalPadding: Design.compactPlainPadding
        }
    }

    Component {
        id: bluetoothItem

        CompactBarItem {
            readonly property bool shown: compact.items.bluetooth && compact.controller.system.bluetooth.available
            theme: compact.theme
            iconName: compact.controller.bluetoothIconName()
            iconSize: Design.compactConnectivityIconSize
            iconOnly: true
            filled: false
            horizontalPadding: Design.compactPlainPadding
        }
    }

    Component {
        id: batteryItem

        BatteryStatus {
            readonly property bool shown: compact.items.battery && compact.controller.system.battery.available
            theme: compact.theme
            controller: compact.controller
            showPercentage: false
            filled: false
            horizontalPadding: Design.compactPlainPadding
        }
    }

    Item {
        anchors.fill: parent
        anchors.leftMargin: Design.compactHorizontalPadding
        anchors.rightMargin: Design.compactHorizontalPadding

        RowLayout {
            id: startGroup
            anchors.left: parent.left
            anchors.right: centerGroup.left
            anchors.rightMargin: Design.compactGroupSpacing
            anchors.verticalCenter: parent.verticalCenter
            height: Design.compactItemHeight
            spacing: Design.compactItemSpacing

            Repeater {
                model: compact.layout.start

                Loader {
                    required property string modelData
                    readonly property bool stretch: modelData === "media"
                    sourceComponent: compact.itemComponents[modelData]
                    visible: item ? item.shown : false
                    Layout.fillWidth: stretch
                    Layout.preferredWidth: item ? item.implicitWidth : 0
                    Layout.preferredHeight: item ? item.implicitHeight : 0
                    Layout.alignment: Qt.AlignVCenter
                }
            }
        }

        Row {
            id: centerGroup
            anchors.centerIn: parent
            height: Design.compactItemHeight
            spacing: Design.compactItemSpacing

            Item {
                visible: compact.controller.recording
                width: Design.recordingDotCompactSize + 4
                height: Design.compactItemHeight
                opacity: 1

                Rectangle {
                    anchors.centerIn: parent
                    width: Design.recordingDotCompactSize
                    height: Design.recordingDotCompactSize
                    radius: width / 2
                    color: compact.theme.colors.error
                }

                SequentialAnimation on opacity {
                    running: compact.controller.recording
                    loops: Animation.Infinite
                    NumberAnimation { from: 1; to: .4; duration: 650; easing.type: Easing.InOutSine }
                    NumberAnimation { from: .4; to: 1; duration: 650; easing.type: Easing.InOutSine }
                }
            }

            DndIndicator {
                theme: compact.theme
                notifications: compact.notifications
            }

            Repeater {
                model: compact.layout.center

                Loader {
                    required property string modelData
                    sourceComponent: compact.itemComponents[modelData]
                    visible: item ? item.shown : false
                    width: item ? item.implicitWidth : 0
                    height: item ? item.implicitHeight : 0
                    y: Math.round((Design.compactItemHeight - height) / 2)
                }
            }
        }

        Row {
            id: endGroup
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            height: Design.compactItemHeight
            spacing: Design.compactItemSpacing

            Repeater {
                id: endRepeater
                model: compact.layout.end

                Loader {
                    required property string modelData
                    sourceComponent: compact.itemComponents[modelData]
                    visible: item ? item.shown : false
                    width: item ? item.implicitWidth : 0
                    height: item ? item.implicitHeight : 0
                    y: Math.round((Design.compactItemHeight - height) / 2)
                }
            }
        }
    }
}
