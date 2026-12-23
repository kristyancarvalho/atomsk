import QtQuick
import ".."

Item {
    id: reorder
    required property var theme
    property var zones: []
    property var entries: ({})
    property var activeOf: name => false
    property var availableOf: name => true
    property string pendingFocus: ""
    property string dragName: ""
    property point dragPoint: Qt.point(0, 0)
    property int dropZone: -1
    property int dropIndex: -1
    property rect indicator: Qt.rect(0, 0, 0, 0)
    readonly property bool dragging: dragName.length > 0
    signal toggled(string name)
    signal moved(string name, string zoneId, int index)

    implicitWidth: stack.implicitWidth
    implicitHeight: stack.implicitHeight

    function slotFor(name) {
        for (let zone = 0; zone < zones.length; zone++) {
            const position = zones[zone].names.indexOf(name)
            const strip = strips.itemAt(zone)
            if (position >= 0 && strip) return strip.slotAt(position)
        }
        return null
    }

    function zoneBounds(strip) {
        const top = strip.mapToItem(reorder, 0, 0).y
        return { top: top, bottom: top + strip.height }
    }

    function updateDrop(point) {
        let best = -1
        let distance = Number.POSITIVE_INFINITY
        for (let index = 0; index < zones.length; index++) {
            const strip = strips.itemAt(index)
            if (!strip) continue
            const bounds = zoneBounds(strip)
            const gap = point.y < bounds.top ? bounds.top - point.y : point.y > bounds.bottom ? point.y - bounds.bottom : 0
            if (gap < distance) {
                distance = gap
                best = index
            }
        }
        if (best < 0) {
            dropZone = -1
            dropIndex = -1
            return
        }
        const strip = strips.itemAt(best)
        const names = zones[best].names
        const others = []
        for (let index = 0; index < names.length; index++) {
            const slot = names[index] === dragName ? null : strip.slotAt(index)
            if (slot) others.push(slot)
        }
        let position = 0
        for (const slot of others) {
            const spot = slot.mapToItem(reorder, 0, 0)
            if (spot.y + slot.height < point.y || (spot.y <= point.y && spot.x + slot.width / 2 < point.x)) position++
        }
        const anchorSlot = position < others.length ? others[position] : others.length ? others[others.length - 1] : null
        if (anchorSlot) {
            const spot = anchorSlot.mapToItem(reorder, 0, 0)
            const after = position >= others.length
            indicator = Qt.rect(after ? spot.x + anchorSlot.width + Design.spacingXs : spot.x - Design.spacingXs - 2, spot.y, 2, anchorSlot.height)
        } else {
            const spot = strip.bodyItem.mapToItem(reorder, Design.spacingSm, Design.spacingSm)
            indicator = Qt.rect(spot.x, spot.y, 2, 36)
        }
        dropZone = best
        dropIndex = position
    }

    function finishDrag() {
        const name = dragName
        const zone = dropZone
        const index = dropIndex
        dragName = ""
        dropZone = -1
        dropIndex = -1
        if (name.length > 0 && zone >= 0) {
            pendingFocus = name
            moved(name, zones[zone].id, index)
        }
    }

    function step(name, zoneIndex, index, key) {
        const names = zones[zoneIndex].names
        let zone = zoneIndex
        let target = index
        if (key === Qt.Key_Left) target = index - 1
        else if (key === Qt.Key_Right) target = index + 1
        else if (key === Qt.Key_Up) zone = zoneIndex - 1
        else if (key === Qt.Key_Down) zone = zoneIndex + 1
        else return false
        if (zone < 0 || zone >= zones.length) return true
        if (zone === zoneIndex && (target < 0 || target >= names.length)) return true
        if (zone !== zoneIndex) target = Math.min(index, zones[zone].names.length)
        pendingFocus = name
        moved(name, zones[zone].id, target)
        return true
    }

    Column {
        id: stack
        width: parent.width
        spacing: Design.spacingSm

        Repeater {
            id: strips
            model: reorder.zones

            Item {
                id: strip
                required property int index
                required property var modelData
                readonly property alias bodyItem: body
                width: stack.width
                implicitHeight: zoneLabel.height + Design.spacingXs + body.height

                function slotAt(position) {
                    return chips.itemAt(position)
                }

                Text {
                    id: zoneLabel
                    x: Design.spacingXs
                    height: 20
                    text: strip.modelData.label
                    color: reorder.theme.colors.mutedForeground
                    font.family: Design.fontFamily
                    font.pixelSize: Design.fontSizeXs
                    font.weight: Design.fontWeightMedium
                    verticalAlignment: Text.AlignVCenter
                }

                Rectangle {
                    id: body
                    y: zoneLabel.height + Design.spacingXs
                    width: parent.width
                    height: Math.max(52, flow.height + Design.spacingSm * 2)
                    radius: Design.radiusSm
                    color: reorder.dropZone === strip.index ? reorder.theme.colors.accentDim : reorder.theme.colors.surfaceElevated
                    opacity: reorder.dropZone === strip.index ? 1 : .9

                    Behavior on color { ColorAnimation { duration: Design.animationFast; easing.type: Design.easingMorph } }

                    Flow {
                        id: flow
                        x: Design.spacingSm
                        y: Design.spacingSm
                        width: body.width - Design.spacingSm * 2
                        spacing: Design.spacingSm

                        Repeater {
                            id: chips
                            model: strip.modelData.names

                            Item {
                                id: slot
                                required property int index
                                required property string modelData
                                readonly property var entry: reorder.entries[modelData] || ({ label: modelData, icon: "" })
                                readonly property alias chipItem: chip
                                width: chip.width
                                height: chip.height
                                opacity: reorder.dragName === modelData ? .3 : 1

                                Component.onCompleted: {
                                    if (reorder.pendingFocus === modelData) {
                                        reorder.pendingFocus = ""
                                        chip.forceActiveFocus(Qt.TabFocusReason)
                                    }
                                }

                                Keys.onPressed: event => {
                                    if ((event.modifiers & Qt.AltModifier) && reorder.step(slot.modelData, strip.index, slot.index, event.key)) event.accepted = true
                                }

                                ToggleChip {
                                    id: chip
                                    theme: reorder.theme
                                    label: slot.entry.label
                                    iconName: slot.entry.icon
                                    active: reorder.activeOf(slot.modelData)
                                    available: reorder.availableOf(slot.modelData)
                                    onClicked: reorder.toggled(slot.modelData)
                                }

                                DragHandler {
                                    target: null
                                    acceptedButtons: Qt.LeftButton
                                    dragThreshold: 6
                                    onActiveChanged: {
                                        if (active) {
                                            reorder.dragName = slot.modelData
                                            reorder.dragPoint = reorder.mapFromItem(null, centroid.scenePosition)
                                            reorder.updateDrop(reorder.dragPoint)
                                        } else {
                                            reorder.finishDrag()
                                        }
                                    }
                                    onCentroidChanged: {
                                        if (!active) return
                                        reorder.dragPoint = reorder.mapFromItem(null, centroid.scenePosition)
                                        reorder.updateDrop(reorder.dragPoint)
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    Rectangle {
        visible: reorder.dragging && reorder.dropZone >= 0
        x: reorder.indicator.x
        y: reorder.indicator.y
        width: reorder.indicator.width
        height: reorder.indicator.height
        radius: 1
        color: reorder.theme.colors.accent
        z: 40
    }

    ToggleChip {
        id: ghost
        readonly property var entry: reorder.entries[reorder.dragName] || ({ label: reorder.dragName, icon: "" })
        visible: reorder.dragging
        enabled: false
        theme: reorder.theme
        label: entry.label
        iconName: entry.icon
        active: reorder.dragging && reorder.activeOf(reorder.dragName)
        x: reorder.dragPoint.x - width / 2
        y: reorder.dragPoint.y - height / 2
        opacity: .92
        z: 50
    }
}
