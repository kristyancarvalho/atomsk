import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Wayland
import Quickshell.Hyprland
import "../components"
import ".."

PanelWindow {
    id: window
    required property var shellScreen
    required property var controller
    required property var theme
    required property var apps
    required property var clipboard
    required property var notifications
    readonly property bool targetScreen: !!shellScreen && controller.targetScreenName === shellScreen.name
    readonly property string localMode: controller.mode === "compact" || !targetScreen ? "compact" : controller.mode
    readonly property bool interactive: localMode !== "compact" && localMode !== "hover"
    readonly property bool fullscreenActive: HyprlandService.monitorHasFullscreen(shellScreen)
    readonly property int availableWidth: shellScreen ? shellScreen.width : 1024
    readonly property int availableHeight: shellScreen ? shellScreen.height : 768
    readonly property string edge: controller.barEdge
    readonly property var barItems: controller.barItems
    readonly property bool mediaShown: barItems.media && controller.mediaAvailable()
    readonly property string align: controller.barAlign
    readonly property bool fill: controller.barFill
    readonly property bool vertical: controller.barVertical
    readonly property int edgeMargin: Design.barMargin(controller.config.shell)
    readonly property int alongMargin: fill ? 0 : edgeMargin
    readonly property int barThickness: Design.barThickness(controller.config.shell)
    readonly property int barLength: Design.barLength(controller.config.shell, vertical ? availableHeight : availableWidth)
    readonly property int safeWidth: vertical ? Math.max(320, availableWidth - edgeMargin - 16) : Math.max(320, availableWidth - 32)
    readonly property int safeHeight: vertical ? Math.max(120, availableHeight - 32) : Math.max(barThickness, availableHeight - edgeMargin - 16)
    readonly property int minimumWidth: vertical ? barThickness : 320
    readonly property int minimumHeight: vertical ? 120 : barThickness
    readonly property int compactWidth: vertical ? barThickness : barLength
    readonly property int compactHeight: vertical ? barLength : barThickness
    readonly property real compactRadius: Design.barRadius(controller.config.shell)
    readonly property bool spansAlong: fill && (vertical ? morphHeight >= availableHeight - 1 : morphWidth >= availableWidth - 1)
    readonly property bool anchorTop: edge === "top" || vertical && (fill || align === "start")
    readonly property bool anchorBottom: edge === "bottom" || vertical && (fill || align === "end")
    readonly property bool anchorLeft: edge === "left" || !vertical && (fill || align === "start")
    readonly property bool anchorRight: edge === "right" || !vertical && (fill || align === "end")
    readonly property bool glassTop: edge === "top" || vertical && align === "start"
    readonly property bool glassBottom: edge === "bottom" || vertical && align === "end"
    readonly property bool glassLeft: edge === "left" || !vertical && align === "start"
    readonly property bool glassRight: edge === "right" || !vertical && align === "end"
    readonly property int morphDuration: Design.reducedMotion ? 1 : Math.max(1, Design.animationMorph)
    readonly property int morphWidthRounded: Math.round(morphWidth)
    readonly property int morphHeightRounded: Math.round(morphHeight)
    readonly property int shadowInset: Math.min(Design.surfaceShadowExtent, edgeMargin)
    readonly property int alongInset: Math.min(Design.surfaceShadowExtent, alongMargin)
    readonly property var desiredGeometry: geometryForMode(localMode)
    property var morphFrom: ({ width: compactWidth, height: compactHeight, radius: compactRadius })
    property var morphTarget: ({ width: compactWidth, height: compactHeight, radius: compactRadius })
    property real morphProgress: 1
    property bool acceptsFocusDismissal: false
    readonly property real morphWidth: Design.clamp(morphFrom.width + (morphTarget.width - morphFrom.width) * morphProgress, minimumWidth, implicitWidth)
    readonly property real morphHeight: Design.clamp(morphFrom.height + (morphTarget.height - morphFrom.height) * morphProgress, minimumHeight, implicitHeight)
    readonly property alias surfaceItem: morphSurface
    readonly property real morphRadius: morphFrom.radius + (morphTarget.radius - morphFrom.radius) * morphProgress
    readonly property int hookRadius: controller.barHooks ? Design.windowRadius : 0
    readonly property int hookRoom: hookRadius
    readonly property real windowLeft: anchorLeft ? margins.left : anchorRight ? availableWidth - width - margins.right : (availableWidth - width) / 2
    readonly property real windowTop: anchorTop ? margins.top : anchorBottom ? availableHeight - height - margins.bottom : (availableHeight - height) / 2
    readonly property real surfaceLeft: windowLeft + morphSurface.x
    readonly property real surfaceTop: windowTop + morphSurface.y
    readonly property real surfaceRight: surfaceLeft + morphSurface.width
    readonly property real surfaceBottom: surfaceTop + morphSurface.height
    readonly property bool touchesTop: hookRadius > 0 && surfaceTop <= .5
    readonly property bool touchesBottom: hookRadius > 0 && surfaceBottom >= availableHeight - .5
    readonly property bool touchesLeft: hookRadius > 0 && surfaceLeft <= .5
    readonly property bool touchesRight: hookRadius > 0 && surfaceRight >= availableWidth - .5
    readonly property var hookSpecs: [
        { corner: "tr", x: surfaceLeft - hookRadius, y: surfaceTop, shown: touchesTop && surfaceLeft >= hookRadius },
        { corner: "tl", x: surfaceRight, y: surfaceTop, shown: touchesTop && availableWidth - surfaceRight >= hookRadius },
        { corner: "br", x: surfaceLeft - hookRadius, y: surfaceBottom - hookRadius, shown: touchesBottom && surfaceLeft >= hookRadius },
        { corner: "bl", x: surfaceRight, y: surfaceBottom - hookRadius, shown: touchesBottom && availableWidth - surfaceRight >= hookRadius },
        { corner: "bl", x: surfaceLeft, y: surfaceTop - hookRadius, shown: touchesLeft && surfaceTop >= hookRadius },
        { corner: "tl", x: surfaceLeft, y: surfaceBottom, shown: touchesLeft && availableHeight - surfaceBottom >= hookRadius },
        { corner: "br", x: surfaceRight - hookRadius, y: surfaceTop - hookRadius, shown: touchesRight && surfaceTop >= hookRadius },
        { corner: "tr", x: surfaceRight - hookRadius, y: surfaceBottom, shown: touchesRight && availableHeight - surfaceBottom >= hookRadius }
    ]

    function cornerRadius(corner) {
        if (hookRadius > 0) {
            const flushTop = touchesTop && (corner === "tl" || corner === "tr")
            const flushBottom = touchesBottom && (corner === "bl" || corner === "br")
            const flushLeft = touchesLeft && (corner === "tl" || corner === "bl")
            const flushRight = touchesRight && (corner === "tr" || corner === "br")
            return flushTop || flushBottom || flushLeft || flushRight ? 0 : morphRadius
        }
        if (!fill) return morphRadius
        const onEdge = edge === "top" && (corner === "tl" || corner === "tr") || edge === "bottom" && (corner === "bl" || corner === "br") || edge === "left" && (corner === "tl" || corner === "bl") || edge === "right" && (corner === "tr" || corner === "br")
        return onEdge || spansAlong ? 0 : morphRadius
    }

    function detailsHeight() {
        const shown = {
            workspaces: barItems.workspaces,
            media: barItems.media && controller.mediaPlaying(),
            clock: barItems.clock,
            weather: barItems.weather && controller.weather.temperature !== null,
            network: barItems.network,
            bluetooth: barItems.bluetooth && controller.system.bluetooth.available,
            battery: barItems.battery && controller.system.battery.available
        }
        const rows = Design.barDetailRows(controller.barLayout, shown, controller.recording, notifications.doNotDisturb)
        const content = rows.reduce((sum, row) => sum + row, 0) + Math.max(0, rows.length - 1) * Design.spacingSm
        return Math.max(minimumHeight, Math.round(content + Design.spacingLg * 2))
    }

    function geometryForMode(mode) {
        let width = compactWidth
        let height = compactHeight
        if (mode === "compact") {
            return { width: compactWidth, height: compactHeight, radius: compactRadius }
        } else if (mode === "hover" && vertical) {
            width = Design.barExpandedThickness
            height = fill ? compactHeight : Math.min(compactHeight, detailsHeight())
        } else if (mode === "hover") {
            width = fill ? compactWidth : Math.min(safeWidth, 860)
            height = mediaShown ? 88 : 64
        } else if (mode === "launcher") {
            width = Math.min(safeWidth, vertical ? 440 : 720)
            height = Design.launcherHeight(controller.launcherResultCount)
        } else if (mode === "wallpaper") {
            width = Math.min(safeWidth, vertical ? 520 : 880)
            const columns = width >= 796 ? 4 : width >= 536 ? 3 : 2
            const rows = Math.max(1, Math.ceil(controller.wallpaperResultCount / columns))
            const cellHeight = Math.max(112, Math.min(142, (width - Design.spacingLg * 2) / columns * .66))
            height = Math.min(vertical ? 700 : 560, 132 + rows * cellHeight)
        } else if (mode === "clipboard") {
            width = Math.min(safeWidth, vertical ? 460 : 700)
            height = Math.min(vertical ? 640 : 500, 120 + Math.max(58, controller.clipboardResultHeight))
        } else if (mode === "control") {
            width = Math.min(safeWidth, 600)
            height = 700
        } else if (mode === "network") {
            width = Math.min(safeWidth, 560)
            height = controller.networkResultCount ? Math.min(492, 76 + controller.networkPromptHeight + Design.listContentHeight(controller.networkResultCount, 56, 6, 58)) : 170
        } else if (mode === "bluetooth") {
            width = Math.min(safeWidth, 560)
            height = controller.system.bluetooth.available && controller.system.bluetooth.devices.length ? Math.min(460, 76 + Design.listContentHeight(controller.system.bluetooth.devices.length, 58, 6, 58)) : 170
        } else if (mode === "settings") {
            width = Math.min(safeWidth, 560)
            height = Design.morphSurfaceMaxHeight
        } else if (mode === "power") {
            width = Math.min(safeWidth, vertical ? 280 : 640)
            height = vertical ? 470 : 300
        } else if (mode === "emoji") {
            const columns = Design.gridColumnCount(Math.min(safeWidth, vertical ? 400 : Design.emojiPickerWidth) - 2 * Design.spacingLg, Design.emojiCellSize)
            width = columns * Design.emojiCellSize + 2 * Design.spacingLg
            height = Math.min(vertical ? 560 : 360, 90 + Design.gridContentHeight(controller.emojiResultCount, columns, Design.emojiCellSize, Design.emojiCellSize))
        } else if (mode === "switcher") {
            width = Math.min(safeWidth, vertical ? 340 : 920)
            height = vertical ? 88 + Math.min(6, Math.max(1, controller.switcherWindows.count)) * 74 : 220
        } else if (mode === "recordingSelector") {
            width = Math.min(safeWidth, vertical ? 260 : 480)
            height = vertical ? 300 : 184
        }
        const stretched = mode === "hover" && fill
        return {
            width: Math.round(Design.clamp(width, minimumWidth, stretched && !vertical ? availableWidth : Math.min(safeWidth, Design.morphSurfaceMaxWidth))),
            height: Math.round(Design.clamp(height, minimumHeight, stretched && vertical ? availableHeight : Math.min(safeHeight, Design.morphSurfaceMaxHeight))),
            radius: Design.radiusIslandExpanded
        }
    }

    function startMorph(nextGeometry) {
        if (Design.morphStyle === "fade") {
            morphAnimation.stop()
            morphFrom = nextGeometry
            morphTarget = nextGeometry
            morphProgress = 1
            contentFade.restart()
            return
        }
        if (contentFade.running) {
            contentFade.stop()
            content.opacity = 1
        }
        if (morphAnimation.running && Math.abs(morphTarget.width - nextGeometry.width) < .5 && Math.abs(morphTarget.height - nextGeometry.height) < .5 && Math.abs(morphTarget.radius - nextGeometry.radius) < .1) return
        const currentGeometry = { width: morphWidth, height: morphHeight, radius: morphRadius }
        if (Math.abs(currentGeometry.width - nextGeometry.width) < .5 && Math.abs(currentGeometry.height - nextGeometry.height) < .5 && Math.abs(currentGeometry.radius - nextGeometry.radius) < .1) {
            morphFrom = nextGeometry
            morphTarget = nextGeometry
            morphProgress = 1
            return
        }
        morphAnimation.stop()
        morphFrom = currentGeometry
        morphTarget = nextGeometry
        morphProgress = 0
        morphAnimation.start()
    }

    function focusPanel() {
        if (!interactive || !content.item) return
        if (content.item.takeInitialFocus) content.item.takeInitialFocus()
        else content.item.forceActiveFocus()
        controller.panelFocusReady = content.item.initialFocusReady ? content.item.initialFocusReady() : content.item.activeFocus
    }

    screen: shellScreen
    visible: shellScreen !== null && controller.barVisible && (!fullscreenActive || interactive)
    anchors.top: anchorTop
    anchors.bottom: anchorBottom
    anchors.left: anchorLeft
    anchors.right: anchorRight
    margins.top: anchorTop ? (edge === "top" ? edgeMargin - shadowInset : alongMargin - alongInset) : 0
    margins.bottom: anchorBottom ? (edge === "bottom" ? edgeMargin - shadowInset : alongMargin - alongInset) : 0
    margins.left: anchorLeft ? (edge === "left" ? edgeMargin - shadowInset : alongMargin - alongInset) : 0
    margins.right: anchorRight ? (edge === "right" ? edgeMargin - shadowInset : alongMargin - alongInset) : 0
    implicitWidth: fill && !vertical ? availableWidth : Math.min(safeWidth, Design.morphSurfaceMaxWidth + Design.morphOvershootMargin) + Design.surfaceShadowExtent * 2 + hookRoom * 2
    implicitHeight: fill && vertical ? availableHeight : Math.min(safeHeight, Design.morphSurfaceMaxHeight + Design.morphOvershootMargin) + Design.surfaceShadowExtent * 2 + hookRoom * 2
    color: "transparent"
    surfaceFormat.opaque: false
    exclusionMode: ExclusionMode.Ignore
    mask: Region { item: morphSurface }
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: interactive ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None

    onDesiredGeometryChanged: startMorph(desiredGeometry)

    HyprlandFocusGrab {
        id: focusGrab
        windows: [window]
        onCleared: {
            if (!window.interactive) return
            if (window.acceptsFocusDismissal) controller.close()
            else focusActivation.restart()
        }
    }

    Glass {
        id: morphSurface
        x: window.glassLeft ? (window.edge === "left" ? window.shadowInset : window.alongInset) : window.glassRight ? parent.width - width - (window.edge === "right" ? window.shadowInset : window.alongInset) : Math.round((parent.width - width) / 2)
        y: window.glassTop ? (window.edge === "top" ? window.shadowInset : window.alongInset) : window.glassBottom ? parent.height - height - (window.edge === "bottom" ? window.shadowInset : window.alongInset) : Math.round((parent.height - height) / 2)
        width: Math.round(window.morphWidth)
        height: Math.round(window.morphHeight)
        radius: window.morphRadius
        topLeftRadius: window.cornerRadius("tl")
        topRightRadius: window.cornerRadius("tr")
        bottomLeftRadius: window.cornerRadius("bl")
        bottomRightRadius: window.cornerRadius("br")
        theme: window.theme
        surfaceOpacity: controller.config.shell.surfaceOpacity
        outlined: false
        z: 1
        clip: true

        HoverHandler {
            id: shellHover
            onHoveredChanged: {
                if (hovered) {
                    hoverClose.stop()
                    if (controller.mode === "compact") hoverOpen.restart()
                } else {
                    hoverOpen.stop()
                    if (window.localMode === "hover") hoverClose.restart()
                }
            }
        }

        TapHandler {
            enabled: window.localMode === "compact" || window.localMode === "hover"
            onPressedChanged: if (pressed) hoverOpen.stop()
            onTapped: controller.openHub(window.shellScreen.name)
        }

        Loader {
            id: content
            width: window.interactive ? Math.round(window.morphTarget.width) : parent.width
            height: window.interactive ? Math.round(window.morphTarget.height) : parent.height
            x: window.glassLeft ? 0 : window.glassRight ? parent.width - width : Math.round((parent.width - width) / 2)
            y: window.glassTop ? 0 : window.glassBottom ? parent.height - height : Math.round((parent.height - height) / 2)
            opacity: 1
            sourceComponent: window.localMode === "launcher" ? launcher : window.localMode === "wallpaper" ? wallpaper : window.localMode === "clipboard" ? clipboardPanel : window.localMode === "control" ? control : window.localMode === "network" ? network : window.localMode === "bluetooth" ? bluetooth : window.localMode === "settings" ? settingsPanel : window.localMode === "power" ? power : window.localMode === "emoji" ? emoji : window.localMode === "switcher" ? switcher : window.localMode === "recordingSelector" ? recordingSelector : window.localMode === "hover" ? (window.vertical ? verticalExpanded : expanded) : (window.vertical ? verticalCompact : compactContent)
            onLoaded: focusTimer.restart()
        }
    }

    Repeater {
        model: 8

        SurfaceHook {
            required property int index
            readonly property var spec: window.hookSpecs[index]
            corner: spec.corner
            radius: window.hookRadius
            color: morphSurface.color
            x: Math.round(spec.x - window.windowLeft)
            y: Math.round(spec.y - window.windowTop)
            opacity: spec.shown ? 1 : 0
            visible: opacity > 0
            z: 1

            Behavior on opacity {
                NumberAnimation { duration: Design.reducedMotion ? 1 : Math.max(1, Design.animationFast); easing.type: Design.easingMorph }
            }
        }
    }

    NumberAnimation {
        id: morphAnimation
        target: window
        property: "morphProgress"
        from: 0
        to: 1
        duration: window.morphDuration
        easing.type: Design.easingPanelMorph
        easing.overshoot: Design.panelMorphOvershoot
    }

    NumberAnimation {
        id: contentFade
        target: content
        property: "opacity"
        from: 0
        to: 1
        duration: window.morphDuration
        easing.type: Design.easingEnter
    }

    Timer {
        id: hoverOpen
        interval: Design.animationFast
        onTriggered: if (shellHover.hovered && controller.mode === "compact" && !window.fullscreenActive) controller.openPanel("hover", window.shellScreen.name)
    }

    Timer {
        id: hoverClose
        interval: 240
        onTriggered: if (window.localMode === "hover") controller.close()
    }

    Timer {
        id: focusTimer
        interval: 0
        onTriggered: window.focusPanel()
    }

    Timer {
        id: focusActivation
        interval: 40
        onTriggered: {
            if (!window.interactive) return
            focusGrab.active = true
            window.focusPanel()
        }
    }

    Timer {
        id: focusDismissalReady
        interval: 240
        onTriggered: if (window.interactive) window.acceptsFocusDismissal = true
    }

    Timer {
        id: recordingSurfaceRelease
        interval: 0
        onTriggered: {
            if (!window.interactive && window.targetScreen && controller.recordingSelecting)
                controller.confirmRecordingSurfaceReleased()
        }
    }

    Component.onCompleted: {
        morphFrom = desiredGeometry
        morphTarget = desiredGeometry
        morphProgress = 1
    }

    onFullscreenActiveChanged: if (fullscreenActive && localMode === "hover") controller.close()
    onInteractiveChanged: {
        if (interactive) {
            acceptsFocusDismissal = false
            focusActivation.restart()
            focusDismissalReady.restart()
        } else {
            acceptsFocusDismissal = false
            focusActivation.stop()
            focusDismissalReady.stop()
            focusGrab.active = false
            if (targetScreen && controller.recordingSelecting) recordingSurfaceRelease.restart()
        }
    }

    Component {
        id: compactContent

        CompactIslandContent {
            shellScreen: window.shellScreen
            controller: window.controller
            theme: window.theme
            notifications: window.notifications
        }
    }

    Component {
        id: verticalCompact

        VerticalIslandContent {
            shellScreen: window.shellScreen
            controller: window.controller
            theme: window.theme
            notifications: window.notifications
        }
    }

    Component {
        id: verticalExpanded

        VerticalIslandDetails {
            shellScreen: window.shellScreen
            controller: window.controller
            theme: window.theme
            notifications: window.notifications
        }
    }

    Component {
        id: expanded

        ExpandedIslandContent {
            shellScreen: window.shellScreen
            controller: window.controller
            theme: window.theme
            notifications: window.notifications
            fill: window.fill
            morphWidth: window.morphWidth
        }
    }

    Component { id: launcher; Launcher { controller: window.controller; theme: window.theme } }
    Component { id: wallpaper; WallpaperPicker { controller: window.controller; theme: window.theme; appService: window.apps } }
    Component { id: clipboardPanel; Clipboard { controller: window.controller; theme: window.theme; clipboard: window.clipboard } }
    Component { id: control; ControlCenter { controller: window.controller; theme: window.theme; notificationServer: window.notifications } }
    Component { id: network; NetworkPanel { controller: window.controller; theme: window.theme } }
    Component { id: bluetooth; BluetoothPanel { controller: window.controller; theme: window.theme } }
    Component { id: settingsPanel; SettingsPanel { controller: window.controller; theme: window.theme } }
    Component { id: power; PowerMenu { controller: window.controller; theme: window.theme; vertical: window.vertical } }
    Component { id: emoji; EmojiPicker { controller: window.controller; theme: window.theme } }
    Component { id: switcher; WindowSwitcher { controller: window.controller; theme: window.theme; vertical: window.vertical } }
    Component { id: recordingSelector; RecordingSelector { controller: window.controller; theme: window.theme; vertical: window.vertical } }
}
