import QtQuick
import ".."

Item {
    id: bar
    required property var shellScreen
    required property var controller
    required property var theme
    required property var notifications
    readonly property var items: controller.barItems
    readonly property var layout: controller.barLayout
    readonly property int sidePadding: Design.spacingSm
    readonly property int rowWidth: width - sidePadding * 2
    readonly property int itemSpacing: Design.compactItemSpacing
    readonly property bool mediaAtEnd: layout.end.indexOf("media") >= 0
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

        Item {
            readonly property bool shown: bar.items.workspaces
            implicitWidth: strip.implicitWidth
            implicitHeight: strip.implicitHeight

            WorkspaceStrip {
                id: strip
                anchors.horizontalCenter: parent.horizontalCenter
                shellScreen: bar.shellScreen
                theme: bar.theme
                vertical: true
            }
        }
    }

    Component {
        id: clockItem

        Column {
            readonly property bool shown: bar.items.clock
            width: parent.width
            spacing: 0

            Text {
                width: parent.width
                text: bar.controller.formattedDate("HH")
                color: bar.theme.colors.foreground
                font.family: Design.fontFamily
                font.pixelSize: Design.compactTextSize
                font.weight: Design.fontWeightSemibold
                horizontalAlignment: Text.AlignHCenter
            }

            Text {
                width: parent.width
                text: bar.controller.formattedDate("mm")
                color: bar.theme.colors.foreground
                font.family: Design.fontFamily
                font.pixelSize: Design.compactTextSize
                font.weight: Design.fontWeightSemibold
                horizontalAlignment: Text.AlignHCenter
            }
        }
    }

    Component {
        id: weatherItem

        Column {
            readonly property bool shown: bar.items.weather && bar.controller.weather.temperature !== null
            width: parent.width
            spacing: 0

            CompactBarItem {
                width: parent.width
                theme: bar.theme
                iconName: bar.controller.weatherIconName(bar.controller.weather.weatherCode)
                iconOnly: true
                filled: false
                horizontalPadding: Design.compactPlainPadding
            }

            Text {
                x: -bar.sidePadding
                width: bar.width
                text: Math.round(Design.safeNumber(bar.controller.weather.temperature, 0)) + "°C"
                color: bar.theme.colors.foreground
                font.family: Design.fontFamily
                font.pixelSize: Design.fontSizeXs
                font.weight: Design.fontWeightMedium
                horizontalAlignment: Text.AlignHCenter
            }
        }
    }

    Component {
        id: networkItem

        CompactBarItem {
            readonly property bool shown: bar.items.network
            width: parent.width
            theme: bar.theme
            iconName: bar.controller.networkIconName()
            iconSize: Design.compactConnectivityIconSize
            iconOnly: true
            filled: false
            horizontalPadding: Design.compactPlainPadding
        }
    }

    Component {
        id: bluetoothItem

        CompactBarItem {
            readonly property bool shown: bar.items.bluetooth && bar.controller.system.bluetooth.available
            width: parent.width
            theme: bar.theme
            iconName: bar.controller.bluetoothIconName()
            iconSize: Design.compactConnectivityIconSize
            iconOnly: true
            filled: false
            horizontalPadding: Design.compactPlainPadding
        }
    }

    Component {
        id: batteryItem

        BatteryStatus {
            readonly property bool shown: bar.items.battery && bar.controller.system.battery.available
            width: parent.width
            theme: bar.theme
            controller: bar.controller
            showPercentage: false
            filled: false
            horizontalPadding: Design.compactPlainPadding
        }
    }

    Column {
        id: topGroup
        anchors.top: parent.top
        anchors.topMargin: Design.spacingMd
        anchors.horizontalCenter: parent.horizontalCenter
        width: bar.rowWidth
        spacing: bar.itemSpacing

        Repeater {
            model: bar.layout.start

            Loader {
                required property string modelData
                sourceComponent: bar.itemComponents[modelData]
                visible: item ? item.shown : false
                width: bar.rowWidth
                height: item ? item.implicitHeight : 0
            }
        }
    }

    Column {
        id: centerGroup
        anchors.centerIn: parent
        width: bar.rowWidth
        spacing: bar.itemSpacing

        Item {
            visible: bar.controller.recording
            width: parent.width
            height: Design.compactItemHeight

            Rectangle {
                anchors.centerIn: parent
                width: Design.recordingDotCompactSize
                height: Design.recordingDotCompactSize
                radius: width / 2
                color: bar.theme.colors.error
            }
        }

        DndIndicator {
            width: parent.width
            theme: bar.theme
            notifications: bar.notifications
        }

        Repeater {
            model: bar.layout.center

            Loader {
                required property string modelData
                sourceComponent: bar.itemComponents[modelData]
                visible: item ? item.shown : false
                width: bar.rowWidth
                height: item ? item.implicitHeight : 0
            }
        }
    }

    Item {
        id: mediaTitle
        readonly property bool wanted: bar.items.media && bar.controller.mediaPlaying()
        readonly property real room: (bar.mediaAtEnd ? bottomGroup.y : centerGroup.y) - bar.itemSpacing * 2 - y
        readonly property real textRoom: room - Design.compactItemHeight - bar.itemSpacing
        visible: wanted && room >= Design.compactItemHeight
        x: bar.sidePadding
        y: bar.mediaAtEnd ? centerGroup.y + centerGroup.height + bar.itemSpacing * 2 : topGroup.y + topGroup.height + bar.itemSpacing * 2
        width: bar.rowWidth
        height: Math.max(0, room)

        CompactBarItem {
            width: parent.width
            theme: bar.theme
            iconName: "media"
            iconOnly: true
            filled: false
            horizontalPadding: Design.compactPlainPadding
        }

        RotatedMarquee {
            id: mediaText
            visible: mediaTitle.textRoom >= 28
            y: Design.compactItemHeight + bar.itemSpacing
            width: parent.width
            height: Math.max(0, Math.min(mediaTitle.textRoom, naturalLength))
            angle: bar.controller.barEdge === "right" ? 90 : -90
            text: bar.controller.mediaArtist() + " — " + bar.controller.mediaTitle()
            color: bar.theme.colors.foreground
        }
    }

    Column {
        id: bottomGroup
        anchors.bottom: parent.bottom
        anchors.bottomMargin: Design.spacingMd
        anchors.horizontalCenter: parent.horizontalCenter
        width: bar.rowWidth
        spacing: bar.itemSpacing

        Repeater {
            model: bar.layout.end

            Loader {
                required property string modelData
                sourceComponent: bar.itemComponents[modelData]
                visible: item ? item.shown : false
                width: bar.rowWidth
                height: item ? item.implicitHeight : 0
            }
        }
    }
}
