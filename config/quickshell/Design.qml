pragma Singleton

import QtQuick

QtObject {
    readonly property string fontFamily: "Google Sans Flex"
    readonly property string fontFamilyIcons: "Symbols Nerd Font Mono"
    readonly property int fontSizeXs: 10
    readonly property int fontSizeSm: 12
    readonly property int fontSizeMd: 14
    readonly property int fontSizeLg: 18
    readonly property int fontSizeXl: 28
    readonly property int fontWeightNormal: Font.Normal
    readonly property int fontWeightMedium: Font.Medium
    readonly property int fontWeightSemibold: Font.DemiBold
    readonly property int iconXs: 14
    readonly property int iconSm: 17
    readonly property int iconMd: 21
    readonly property int iconLg: 30
    readonly property int spacingXs: 4
    readonly property int spacingSm: 8
    readonly property int spacingMd: 12
    readonly property int spacingLg: 18
    readonly property int shellTopMargin: 8
    readonly property int compactBarHeight: 44
    property int windowOuterGap: 10
    readonly property int compactWidthMin: 580
    readonly property int compactWidthMax: 680
    readonly property int compactItemHeight: 30
    readonly property int compactIconSize: 16
    readonly property int compactConnectivityIconSize: 13
    readonly property int compactConnectivityTextSize: 11
    readonly property int compactTextSize: 12
    readonly property int compactHorizontalPadding: 16
    readonly property int compactPillPadding: 10
    readonly property int compactPlainPadding: 4
    readonly property int compactItemSpacing: spacingSm
    readonly property int compactGroupSpacing: spacingMd
    readonly property int compactSeparatorHeight: 16
    readonly property int compactSeparatorWidth: 1
    property int cornerRadiusPreset: 1
    property real shellSurfaceOpacity: .9
    property var radiusScales: []
    property var windowRadii: []
    property var notificationScales: [0.8, 0.9, 1, 1.15, 1.3]
    property var barLengths: [520, 620, 740, 860]
    property var barThicknesses: [36, 44, 52, 60]
    property var barMargins: [0, 4, 8, 14]
    readonly property var barEdges: ["top", "bottom", "left", "right"]
    readonly property var barAlignments: ["start", "center", "end"]
    readonly property var barItemNames: ["workspaces", "media", "clock", "weather", "network", "bluetooth", "battery"]
    readonly property var barZoneNames: ["start", "center", "end"]
    readonly property var defaultBarLayout: ({
        start: ["workspaces", "media"],
        center: ["clock", "weather"],
        end: ["network", "bluetooth", "battery"]
    })
    readonly property int barExpandedThickness: 240
    readonly property int barPresetLevels: 4
    readonly property int fineLevels: 7
    readonly property int presetVersion: 2
    readonly property int barMediaCardHeight: 112
    readonly property real radiusScale: radiusScales[cornerRadiusPreset] || 1
    readonly property int windowRadius: Math.max(0, Math.round(safeNumber(windowRadii[cornerRadiusPreset], 14)))
    readonly property int radiusSmall: Math.max(2, Math.round(6 * radiusScale))
    readonly property int radiusDefault: Math.max(3, Math.round(9 * radiusScale))
    readonly property int radiusLarge: Math.max(5, Math.round(16 * radiusScale))
    function themedSurfaceOpacity(baseOpacity) {
        if (shellSurfaceOpacity >= .999) return 1
        return clamp(baseOpacity * shellSurfaceOpacity / .9, 0, 1)
    }
    readonly property int radiusXs: radiusSmall
    readonly property int radiusSm: radiusDefault
    readonly property int radiusMd: radiusLarge
    readonly property int radiusLg: radiusLarge
    readonly property int radiusIslandCompact: radiusDefault
    readonly property int radiusIslandExpanded: radiusLarge
    readonly property int compactRadius: radiusDefault
    property bool reducedMotion: false
    property real animationScale: 1
    property int animationInstantBase: 80
    property int animationFastBase: 110
    property int animationMorphBase: 150
    readonly property int animationInstant: reducedMotion ? 0 : Math.round(animationInstantBase * animationScale)
    readonly property int animationFast: reducedMotion ? 0 : Math.round(animationFastBase * animationScale)
    readonly property int animationMorph: reducedMotion ? 0 : Math.round(animationMorphBase * animationScale)
    property int easingEnter: Easing.OutQuart
    property int easingExit: Easing.InCubic
    property int easingMorph: Easing.OutQuart
    property int easingPanelMorph: Easing.OutBack
    property int easingMove: Easing.InOutCubic
    property real panelMorphOvershoot: .8
    property real cardOvershoot: .35
    property string morphStyle: "geometry"
    readonly property var easingTypes: ({
        Linear: Easing.Linear,
        InQuad: Easing.InQuad,
        OutQuad: Easing.OutQuad,
        InOutQuad: Easing.InOutQuad,
        InCubic: Easing.InCubic,
        OutCubic: Easing.OutCubic,
        InOutCubic: Easing.InOutCubic,
        OutQuart: Easing.OutQuart,
        InOutQuart: Easing.InOutQuart,
        OutQuint: Easing.OutQuint,
        InOutQuint: Easing.InOutQuint,
        OutExpo: Easing.OutExpo,
        OutBack: Easing.OutBack
    })
    function easingType(name, fallback) {
        return typeof name === "string" && easingTypes[name] !== undefined ? easingTypes[name] : fallback
    }
    function durationValue(value, fallback) {
        return Number.isInteger(value) && value > 0 ? value : fallback
    }
    function overshootValue(value, fallback) {
        return typeof value === "number" && Number.isFinite(value) && value >= 0 ? value : fallback
    }
    function applyAnimationPack(pack) {
        const shell = pack && typeof pack.shell === "object" && pack.shell ? pack.shell : {}
        const easing = shell.easing && typeof shell.easing === "object" ? shell.easing : {}
        const durations = shell.durations && typeof shell.durations === "object" ? shell.durations : {}
        easingEnter = easingType(easing.enter, Easing.OutQuart)
        easingExit = easingType(easing.exit, Easing.InCubic)
        easingMorph = easingType(easing.morph, Easing.OutQuart)
        easingMove = easingType(easing.move, Easing.InOutCubic)
        easingPanelMorph = easingType(easing.panel, Easing.OutBack)
        panelMorphOvershoot = overshootValue(shell.overshoot, .8)
        cardOvershoot = overshootValue(shell.cardOvershoot, .35)
        animationInstantBase = durationValue(durations.instant, 80)
        animationFastBase = durationValue(durations.fast, 110)
        animationMorphBase = durationValue(durations.morph, 150)
        morphStyle = shell.morphStyle === "fade" ? "fade" : "geometry"
    }
    readonly property int recordingDotCompactSize: 8
    readonly property int workspaceCellSize: 24
    readonly property int workspaceCellSpacing: 4
    readonly property int morphSurfaceMaxWidth: 920
    readonly property int morphSurfaceMaxHeight: 880
    readonly property int morphOvershootMargin: 16
    readonly property int launcherMaximumVisibleResults: 6
    readonly property int launcherResultRowHeight: 54
    readonly property int launcherResultSpacing: 5
    readonly property int launcherBaseHeight: 136
    readonly property int emojiColumnCount: 8
    readonly property int emojiButtonSize: 50
    readonly property int emojiCellSpacing: spacingSm
    readonly property int emojiCellSize: emojiButtonSize + emojiCellSpacing
    readonly property int emojiGridWidth: emojiColumnCount * emojiCellSize
    readonly property int emojiPickerWidth: emojiGridWidth + 2 * spacingLg
    readonly property int widgetHeaderHeight: 20
    readonly property int widgetIconSize: 16
    readonly property int widgetInnerPadding: 10
    readonly property int widgetDataRowHeight: 28
    readonly property int desktopWidgetGap: 12
    readonly property int desktopWidgetColumnGap: 16
    readonly property real widgetScale: 1.18
    readonly property int barHeight: compactBarHeight
    readonly property int barPillHeight: compactItemHeight
    readonly property int barPaddingHorizontal: compactHorizontalPadding
    readonly property int barPillPadding: compactPillPadding
    readonly property int barItemGap: compactItemSpacing
    readonly property int barIconSize: compactIconSize
    readonly property int barFontSize: compactTextSize
    readonly property int separatorHeight: compactSeparatorHeight
    readonly property int separatorWidth: compactSeparatorWidth
    readonly property int outlineWidth: 1
    readonly property int surfaceShadowRadius: 12
    property var shadowExtents: [6, 10, 14, 18, 24, 30, 38]
    property int shadowLevel: 3
    readonly property int surfaceShadowExtent: shadowExtents[Math.max(0, Math.min(shadowExtents.length - 1, shadowLevel))]
    readonly property int surfaceShadowSlice: surfaceShadowExtent + surfaceShadowRadius
    readonly property real surfaceShadowOpacity: .28
    readonly property int surfaceShadowTransition: animationFast
    readonly property int historyLimit: 60
    readonly property int notificationHistoryLimit: 80
    readonly property int notificationCardMinimumHeight: 76
    readonly property int notificationHistoryRowHeight: 68
    readonly property int notificationSpacing: 7
    readonly property int notificationWidth: 360
    readonly property int notificationPaddingY: 9
    readonly property int hubPillSectionSpacing: spacingXs
    readonly property int hubNotificationSectionSpacing: spacingSm
    readonly property var icons: ({
        application: "󰀻",
        search: "󰍉",
        refresh: "󰑐",
        close: "󰅖",
        check: "󰄬",
        clear: "󰆴",
        clipboard: "󰅌",
        image: "󰋩",
        wifiDisconnected: "󰤮",
        wifiOutline: "󰤯",
        wifiWeak: "󰤟",
        wifiMedium: "󰤢",
        wifiStrong: "󰤨",
        ethernet: "󰈀",
        networkOff: "󰤭",
        lock: "󰌾",
        bluetooth: "󰂯",
        bluetoothConnected: "󰂱",
        bluetoothOff: "󰂲",
        battery0: "",
        battery1: "",
        battery2: "",
        battery3: "",
        battery4: "",
        charging: "",
        batteryMissing: "󰂑",
        weatherClear: "󰖙",
        weatherPartlyCloudy: "󰖕",
        weatherCloudy: "󰖐",
        weatherFog: "󰖑",
        weatherRain: "󰖗",
        weatherSnow: "󰖘",
        weatherStorm: "󰙾",
        media: "󰝚",
        previous: "󰒮",
        play: "󰐊",
        pause: "󰏤",
        next: "󰒭",
        volume: "󰕾",
        volumeLow: "󰕿",
        volumeMuted: "󰝟",
        microphone: "󰍬",
        microphoneMuted: "󰍭",
        brightness: "󰃠",
        notification: "󰂚",
        notificationOff: "󰂛",
        power: "󰐥",
        reboot: "󰜉",
        suspend: "󰒲",
        logout: "󰍃",
        night: "󰖔",
        lightTheme: "󰖨",
        whiteTemperature: "󰔏",
        powerSaver: "󰌪",
        colorPicker: "󰏘",
        settings: "󰒓",
        layout: "󰕰",
        chevronRight: "󰅂",
        secure: "󰌾",
        temperature: "󰔏",
        memory: "󰍛",
        cpu: "󰻠",
        performance: "󰄧",
        gpu: "󰢮",
        networkSpeed: "󰓅",
        networkDownload: "󰇚",
        networkUpload: "󰕒",
        storage: "󰋊",
        uptime: "󰔚",
        services: "󰒋",
        tasks: "󰄬",
        processes: "󰧑",
        calendar: "󰃭",
        recordRegion: "󰩭",
        recordMonitor: "󰍹",
        dockTop: "󱔓",
        alignCenter: "󰉠",
        expandHorizontal: "󰡎",
        expandVertical: "󰡏",
        fullscreen: "󰊓",
        apps: "󰀻",
        widgets: "󰜬",
        clockOutline: "󰅐",
        opacity: "󰗌",
        blur: "󰂵",
        roundedCorner: "󰘇",
        tune: "󰘮",
        grid: "󰋁",
        margin: "󰍓",
        speedometer: "󰓅",
        animation: "󰗘",
        borderOutside: "󰃎",
        shadow: "󰘷"
    })

    function icon(name) {
        return icons[name] || icons.application
    }

    function safeText(value, fallback) {
        if (value === undefined || value === null) return fallback || ""
        const text = String(value).trim()
        if (!text || text === "undefined" || text === "null" || text === "NaN") return fallback || ""
        return text
    }

    function safeNumber(value, fallback) {
        const number = Number(value)
        return Number.isFinite(number) ? number : (fallback || 0)
    }

    function clamp(value, minimum, maximum) {
        return Math.max(minimum, Math.min(maximum, safeNumber(value, minimum)))
    }

    function desaturate(color, amount) {
        const strength = clamp(amount, 0, 1)
        const gray = color.r * .2126 + color.g * .7152 + color.b * .0722
        return Qt.rgba(
            color.r + (gray - color.r) * strength,
            color.g + (gray - color.g) * strength,
            color.b + (gray - color.b) * strength,
            color.a
        )
    }

    function formatDuration(seconds) {
        const value = Math.max(0, Math.floor(safeNumber(seconds, 0)))
        const minutes = Math.floor(value / 60)
        return minutes + ":" + String(value % 60).padStart(2, "0")
    }

    function formatRecordingDuration(seconds) {
        const value = Math.max(0, Math.floor(safeNumber(seconds, 0)))
        const hours = Math.floor(value / 3600)
        const minutes = Math.floor(value % 3600 / 60)
        const remaining = String(value % 60).padStart(2, "0")
        if (hours > 0) return String(hours).padStart(2, "0") + ":" + String(minutes).padStart(2, "0") + ":" + remaining
        return String(minutes).padStart(2, "0") + ":" + remaining
    }

    function notificationCount(count) {
        const value = Math.max(0, Math.floor(safeNumber(count, 0)))
        if (value === 0) return I18n.tr("notifications.savedNone")
        return value === 1 ? I18n.tr("notifications.savedOne") : I18n.tr("notifications.savedMany", { count: value })
    }

    function finePreset(value, fallback) {
        return Number.isInteger(value) && value >= 0 && value < fineLevels ? value : fallback
    }

    function barPreset(value, fallback) {
        return Number.isInteger(value) && value >= 0 && value < barPresetLevels ? value : fallback
    }

    function normalizeBarLayout(stored) {
        const source = stored && typeof stored === "object" && !Array.isArray(stored) ? stored : {}
        const layout = { start: [], center: [], end: [] }
        const seen = {}
        for (const zone of barZoneNames) {
            const names = Array.isArray(source[zone]) ? source[zone] : []
            for (const name of names) {
                if (typeof name !== "string" || barItemNames.indexOf(name) < 0 || seen[name] || (name === "media" && zone === "center")) continue
                seen[name] = true
                layout[zone].push(name)
            }
        }
        for (const zone of barZoneNames) {
            for (const name of defaultBarLayout[zone]) {
                if (seen[name]) continue
                seen[name] = true
                layout[zone].push(name)
            }
        }
        return layout
    }

    function moveInBarLayout(layout, name, zone, index) {
        if (barZoneNames.indexOf(zone) < 0 || barItemNames.indexOf(name) < 0 || (name === "media" && zone === "center")) return normalizeBarLayout(layout)
        const moved = normalizeBarLayout(layout)
        for (const key of barZoneNames) moved[key] = moved[key].filter(entry => entry !== name)
        const target = moved[zone]
        const position = Number.isInteger(index) ? Math.max(0, Math.min(index, target.length)) : target.length
        target.splice(position, 0, name)
        return moved
    }

    readonly property var defaultWidgetColumns: [
        ["clock", "weather", "system", "network", "storage"],
        ["uptime", "sensors", "services", "tasks", "processes", "media"]
    ]
    readonly property var widgetNames: ["clock", "weather", "media", "system", "network", "storage", "sensors", "uptime", "services", "tasks", "processes"]

    function normalizeWidgetColumns(stored) {
        const source = Array.isArray(stored) ? stored : []
        const columns = [[], []]
        const seen = {}
        for (let index = 0; index < 2; index++) {
            const names = Array.isArray(source[index]) ? source[index] : []
            for (const name of names) {
                if (typeof name !== "string" || widgetNames.indexOf(name) < 0 || seen[name]) continue
                seen[name] = true
                columns[index].push(name)
            }
        }
        for (let index = 0; index < 2; index++) {
            for (const name of defaultWidgetColumns[index]) {
                if (seen[name]) continue
                seen[name] = true
                columns[index].push(name)
            }
        }
        return columns
    }

    function moveInWidgetColumns(columns, name, column, index) {
        if (widgetNames.indexOf(name) < 0 || (column !== 0 && column !== 1)) return normalizeWidgetColumns(columns)
        const moved = normalizeWidgetColumns(columns).map(names => names.filter(entry => entry !== name))
        const target = moved[column]
        const position = Number.isInteger(index) ? Math.max(0, Math.min(index, target.length)) : target.length
        target.splice(position, 0, name)
        return moved
    }

    function widgetColumnSlots(names) {
        const slots = []
        for (let index = 0; index < names.length; index++) {
            const name = names[index]
            const next = names[index + 1]
            if ((name === "clock" && next === "weather") || (name === "weather" && next === "clock")) {
                slots.push({ key: "time", clock: true, weather: true })
                index++
            } else if (name === "clock" || name === "weather") {
                slots.push({ key: "time", clock: name === "clock", weather: name === "weather" })
            } else {
                slots.push({ key: name })
            }
        }
        return slots
    }

    function barDetailSlots(names) {
        const slots = []
        for (let index = 0; index < names.length; index++) {
            const name = names[index]
            const next = names[index + 1]
            if ((name === "clock" && next === "weather") || (name === "weather" && next === "clock")) {
                slots.push({ key: "time", clock: true, weather: true })
                index++
            } else if (name === "clock" || name === "weather") {
                slots.push({ key: "time", clock: name === "clock", weather: name === "weather" })
            } else {
                slots.push({ key: name })
            }
        }
        return slots
    }

    function barDetailRows(layout, shown, recording, doNotDisturb) {
        const rows = []
        let previous = false
        for (const zone of barZoneNames) {
            const zoneRows = []
            if (zone === "center") {
                if (recording) zoneRows.push(compactItemHeight)
                if (doNotDisturb) zoneRows.push(compactItemHeight)
            }
            for (const slot of barDetailSlots(layout[zone])) {
                if (slot.key === "time") {
                    const clock = slot.clock && shown.clock
                    if (clock || slot.weather && shown.weather) zoneRows.push(clock ? 40 : compactItemHeight)
                } else if (shown[slot.key]) {
                    zoneRows.push(slot.key === "workspaces" ? workspaceCellSize : slot.key === "media" ? barMediaCardHeight : compactItemHeight)
                }
            }
            if (!zoneRows.length) continue
            if (previous) rows.push(1)
            for (const height of zoneRows) rows.push(height)
            previous = true
        }
        return rows
    }

    function barConfig(shellConfig) {
        const stored = shellConfig && shellConfig.bar && typeof shellConfig.bar === "object" ? shellConfig.bar : {}
        const storedItems = stored.items && typeof stored.items === "object" ? stored.items : {}
        const items = {}
        for (let index = 0; index < barItemNames.length; index++) items[barItemNames[index]] = storedItems[barItemNames[index]] !== false
        return {
            edge: barEdges.indexOf(stored.edge) >= 0 ? stored.edge : "top",
            align: barAlignments.indexOf(stored.align) >= 0 ? stored.align : "center",
            fill: stored.fill === true,
            lengthPreset: barPreset(stored.lengthPreset, 1),
            thicknessPreset: barPreset(stored.thicknessPreset, 1),
            marginPreset: barPreset(stored.marginPreset, 2),
            hooks: stored.hooks === true,
            items: items,
            layout: normalizeBarLayout(stored.layout)
        }
    }

    function nearestPreset(values, target) {
        let closest = 0
        for (let index = 1; index < values.length; index++) {
            if (Math.abs(values[index] - target) < Math.abs(values[closest] - target)) closest = index
        }
        return closest
    }

    function barFromLegacy(shellConfig) {
        const source = shellConfig || {}
        const width = Number(source.islandWidth)
        const height = Number(source.compactHeight)
        const margin = Number(source.topMargin)
        return {
            marginPreset: Number.isFinite(margin) ? nearestPreset(barMargins, Math.max(0, margin)) : 2,
            lengthPreset: Number.isFinite(width) ? nearestPreset(barLengths, clamp(width, compactWidthMin, compactWidthMax)) : 1,
            thicknessPreset: Number.isFinite(height) ? nearestPreset(barThicknesses, Math.max(compactBarHeight, height)) : 1
        }
    }

    readonly property var notificationAlignments: ["left", "center", "right"]
    readonly property var notificationPositions: ["top", "bottom"]
    readonly property int notificationSizeLevels: 5

    function notificationSize(level) {
        const value = Number(level)
        return Number.isInteger(value) && value >= 0 && value < notificationSizeLevels ? value : 2
    }

    function notificationScale(level) {
        return safeNumber(notificationScales[notificationSize(level)], 1)
    }

    function barVertical(shellConfig) {
        const edge = barConfig(shellConfig).edge
        return edge === "left" || edge === "right"
    }

    function barThickness(shellConfig) {
        return barThicknesses[barConfig(shellConfig).thicknessPreset]
    }

    function barLength(shellConfig, screenLength) {
        const bar = barConfig(shellConfig)
        const available = Math.max(320, safeNumber(screenLength, 1024))
        return bar.fill ? available : Math.min(available - 32, barLengths[bar.lengthPreset])
    }

    function barMargin(shellConfig) {
        return barConfig(shellConfig).fill ? 0 : barEdgeMargin(shellConfig)
    }

    function barEdgeMargin(shellConfig) {
        return barMargins[barConfig(shellConfig).marginPreset]
    }

    function barReserved(shellConfig) {
        return barMargin(shellConfig) + barThickness(shellConfig) + compactGap(shellConfig)
    }

    function barInsets(shellConfig) {
        const edge = barConfig(shellConfig).edge
        const reserved = barReserved(shellConfig)
        return {
            top: edge === "top" ? reserved : 0,
            bottom: edge === "bottom" ? reserved : 0,
            left: edge === "left" ? reserved : 0,
            right: edge === "right" ? reserved : 0
        }
    }

    function barRadius(shellConfig) {
        return barConfig(shellConfig).fill ? 0 : radiusIslandCompact
    }

    function barItemHeight(thickness) {
        return Math.min(compactItemHeight, Math.max(20, safeNumber(thickness, compactBarHeight) - 10))
    }

    function compactGap(shellConfig) {
        return Math.max(0, barMargin(shellConfig) - Math.max(0, Math.round(safeNumber(windowOuterGap, 0))))
    }

    function launcherHeight(resultCount) {
        const visibleRows = Math.max(1, Math.min(launcherMaximumVisibleResults, Math.floor(safeNumber(resultCount, 0))))
        return launcherBaseHeight + visibleRows * launcherResultRowHeight + Math.max(0, visibleRows - 1) * launcherResultSpacing
    }

    function listContentHeight(count, rowHeight, spacing, emptyHeight) {
        const rows = Math.max(0, Math.floor(safeNumber(count, 0)))
        if (!rows) return Math.max(0, safeNumber(emptyHeight, rowHeight))
        return rows * Math.max(0, safeNumber(rowHeight, 0)) + Math.max(0, rows - 1) * Math.max(0, safeNumber(spacing, 0))
    }

    function variableListContentHeight(itemHeight, count, spacing, emptyHeight) {
        const rows = Math.max(0, Math.floor(safeNumber(count, 0)))
        if (!rows) return Math.max(0, safeNumber(emptyHeight, 0))
        return Math.max(0, safeNumber(itemHeight, 0)) + Math.max(0, rows - 1) * Math.max(0, safeNumber(spacing, 0))
    }

    function gridContentHeight(count, columns, cellHeight, emptyHeight) {
        const cells = Math.max(0, Math.floor(safeNumber(count, 0)))
        const columnCount = Math.max(1, Math.floor(safeNumber(columns, 1)))
        const rows = Math.ceil(cells / columnCount)
        return rows ? rows * Math.max(0, safeNumber(cellHeight, 0)) : Math.max(0, safeNumber(emptyHeight, cellHeight))
    }

    function gridColumnCount(width, cellWidth) {
        return Math.max(1, Math.floor(Math.max(0, safeNumber(width, 0)) / Math.max(1, safeNumber(cellWidth, 1))))
    }
}
