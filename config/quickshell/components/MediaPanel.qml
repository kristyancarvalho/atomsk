import QtQuick
import ".."

Item {
    id: media
    required property var controller
    required property var theme
    readonly property bool playing: controller.mediaPlayer !== null && controller.mediaPlayer.isPlaying === true

    implicitHeight: Design.barMediaCardHeight

    Column {
        anchors.fill: parent
        spacing: Design.spacingSm

        Row {
            width: parent.width
            height: 56
            spacing: Design.spacingMd

            Rectangle {
                id: cover
                width: 56
                height: 56
                radius: Design.radiusSm
                color: media.theme.colors.surfaceElevated
                clip: true

                RoundedImage {
                    id: artwork
                    anchors.fill: parent
                    source: media.controller.mediaArtUrl()
                    fillMode: Image.PreserveAspectCrop
                    asynchronous: true
                    cache: true
                    radius: cover.radius
                }

                ShellIcon {
                    anchors.centerIn: parent
                    visible: artwork.status !== Image.Ready
                    name: media.controller.applicationIcon(media.controller.mediaPlayer ? media.controller.mediaPlayer.desktopEntry : "")
                    fallback: "application-x-executable"
                    fallbackGlyph: "media"
                    iconSize: Design.iconLg
                }
            }

            Column {
                width: parent.width - cover.width - parent.spacing
                anchors.verticalCenter: parent.verticalCenter
                spacing: 3

                Text {
                    width: parent.width
                    text: media.controller.mediaTitle()
                    color: media.theme.colors.foreground
                    font.family: Design.fontFamily
                    font.pixelSize: Design.fontSizeSm
                    font.weight: Design.fontWeightSemibold
                    elide: Text.ElideRight
                }

                Text {
                    width: parent.width
                    text: media.controller.mediaArtist()
                    color: media.theme.colors.mutedForeground
                    font.family: Design.fontFamily
                    font.pixelSize: Design.fontSizeXs
                    elide: Text.ElideRight
                }
            }
        }

        Rectangle {
            width: parent.width
            height: 4
            radius: height / 2
            color: media.theme.colors.surfaceVariant

            Rectangle {
                width: parent.width * media.controller.mediaProgress()
                height: parent.height
                radius: parent.radius
                color: media.theme.colors.accent
            }
        }

        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: Design.spacingXs

            ShellButton { theme: media.theme; compact: true; iconName: "previous"; onClicked: media.controller.mediaPrevious() }
            ShellButton { theme: media.theme; compact: true; iconName: media.playing ? "pause" : "play"; onClicked: media.controller.mediaToggle() }
            ShellButton { theme: media.theme; compact: true; iconName: "next"; onClicked: media.controller.mediaNext() }
        }
    }
}
