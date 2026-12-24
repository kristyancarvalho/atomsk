import QtQuick
import QtQuick.Layouts
import "../components"
import ".."

FocusScope {
    id: panel
    required property var controller
    required property var theme
    property string feedback: ""
    readonly property var schedule: controller.config.appearance.schedule || ({})
    readonly property int appearanceIndex: schedule.enabled ? 0 : controller.lightTheme ? 1 : 2
    readonly property bool vertical: controller.barVertical
    readonly property var animationPackOrder: ["atomsk", "snappy", "playful", "fluid", "minimal"]
    readonly property var barItemEntries: [
        { name: "workspaces", label: I18n.tr("settings.itemWorkspaces"), icon: "apps" },
        { name: "media", label: I18n.tr("settings.itemMedia"), icon: "media" },
        { name: "clock", label: I18n.tr("settings.itemClock"), icon: "clockOutline" },
        { name: "weather", label: I18n.tr("settings.itemWeather"), icon: "weatherPartlyCloudy" },
        { name: "network", label: I18n.tr("settings.itemNetwork"), icon: "wifiStrong" },
        { name: "bluetooth", label: I18n.tr("settings.itemBluetooth"), icon: "bluetooth" },
        { name: "battery", label: I18n.tr("settings.itemBattery"), icon: "battery3" }
    ]
    readonly property var widgetEntries: [
        { name: "clock", label: I18n.tr("settings.widgetClock"), icon: "calendar" },
        { name: "weather", label: I18n.tr("settings.widgetWeather"), icon: "weatherClear" },
        { name: "media", label: I18n.tr("settings.widgetMedia"), icon: "media" },
        { name: "system", label: I18n.tr("widgets.system"), icon: "performance" },
        { name: "network", label: I18n.tr("widgets.network"), icon: "networkSpeed" },
        { name: "storage", label: I18n.tr("widgets.storage"), icon: "storage" },
        { name: "sensors", label: I18n.tr("widgets.sensors"), icon: "temperature" },
        { name: "uptime", label: I18n.tr("widgets.uptime"), icon: "uptime" },
        { name: "services", label: I18n.tr("widgets.services"), icon: "services" },
        { name: "tasks", label: I18n.tr("widgets.tasks"), icon: "tasks" },
        { name: "processes", label: I18n.tr("widgets.processes"), icon: "processes" }
    ]

    readonly property var barEntryMap: entryMap(barItemEntries)
    readonly property var widgetEntryMap: entryMap(widgetEntries)
    readonly property var barZones: [
        { id: "start", label: vertical ? I18n.tr("settings.zoneTop") : I18n.tr("settings.zoneStart"), names: controller.barLayout.start },
        { id: "center", label: vertical ? I18n.tr("settings.zoneMiddle") : I18n.tr("settings.zoneCenter"), names: controller.barLayout.center },
        { id: "end", label: vertical ? I18n.tr("settings.zoneBottom") : I18n.tr("settings.zoneEnd"), names: controller.barLayout.end }
    ]
    readonly property var widgetZones: [
        { id: "0", label: I18n.tr("settings.columnOne"), names: controller.widgetColumns[0] },
        { id: "1", label: I18n.tr("settings.columnTwo"), names: controller.widgetColumns[1] }
    ]

    function entryMap(list) {
        const map = {}
        for (const entry of list) map[entry.name] = entry
        return map
    }

    function validTime(value) {
        const match = /^(\d{2}):(\d{2})$/.exec(value)
        return match && Number(match[1]) < 24 && Number(match[2]) < 60
    }

    function saveSchedule() {
        feedback = ""
        if (!validTime(lightStart.text) || !validTime(darkStart.text)) {
            feedback = I18n.tr("settings.invalidTime")
            return
        }
        if (lightStart.text === darkStart.text) {
            feedback = I18n.tr("settings.sameTime")
            return
        }
        controller.setThemeSchedule(lightStart.text, darkStart.text, true)
        feedback = I18n.tr("settings.saved")
    }

    function takeInitialFocus() {
        appearance.forceActiveFocus(Qt.ShortcutFocusReason)
    }

    function initialFocusReady() {
        return appearance.activeFocus || palette.activeFocus || temperature.activeFocus || opacity.activeFocus || corners.activeFocus || blur.activeFocus || layout.activeFocus || resetButton.activeFocus || barEdge.activeFocus || barAlign.activeFocus || barWidth.activeFocus || barHeight.activeFocus || barMargin.activeFocus || barFill.activeFocus || windowGaps.activeFocus || windowBorders.activeFocus || windowShadows.activeFocus || barShadow.activeFocus || barHooks.activeFocus || notificationAlign.activeFocus || notificationPosition.activeFocus || notificationSize.activeFocus || notificationTest.activeFocus || shadowSpread.activeFocus || animationSpeed.activeFocus || windowAnimations.activeFocus || lightStart.inputActiveFocus || darkStart.inputActiveFocus
    }

    focus: true
    Keys.onEscapePressed: event => {
        controller.close()
        event.accepted = true
    }

    Flickable {
        id: scroller
        anchors.fill: parent
        contentWidth: width
        contentHeight: content.implicitHeight + Design.spacingLg * 2
        boundsBehavior: Flickable.StopAtBounds
        clip: true

        ColumnLayout {
            id: content
            x: Design.spacingLg
            y: Design.spacingLg
            width: scroller.width - Design.spacingLg * 2
            spacing: Design.spacingMd

            RowLayout {
                Layout.fillWidth: true
                spacing: Design.spacingSm

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: Design.spacingXs

                    Text {
                        Layout.fillWidth: true
                        text: I18n.tr("settings.title")
                        color: panel.theme.colors.foreground
                        font.family: Design.fontFamily
                        font.pixelSize: Design.fontSizeLg
                        font.weight: Design.fontWeightSemibold
                    }

                    Text {
                        Layout.fillWidth: true
                        text: I18n.tr("settings.description")
                        color: panel.theme.colors.mutedForeground
                        font.family: Design.fontFamily
                        font.pixelSize: Design.fontSizeSm
                    }
                }

                ShellButton {
                    theme: panel.theme
                    iconName: "close"
                    compact: true
                    onClicked: panel.controller.close()
                }
            }

            ShellButton {
                id: resetButton
                Layout.fillWidth: true
                theme: panel.theme
                text: I18n.tr("settings.reset")
                iconName: "refresh"
                onClicked: panel.controller.resetAllSettings()
            }

            SettingCard {
                Layout.fillWidth: true
                theme: panel.theme
                title: I18n.tr("settings.sectionTheme")

                AppearanceChoice {
                    id: appearance
                    width: parent.width
                    inline: true
                    theme: panel.theme
                    label: I18n.tr("settings.appearance")
                    iconName: "lightTheme"
                    options: [I18n.tr("settings.auto"), I18n.tr("settings.light"), I18n.tr("settings.dark")]
                    value: panel.appearanceIndex
                    onChanged: value => panel.controller.setAppearanceMode(["auto", "light", "dark"][value])
                }

                Item {
                    visible: panel.schedule.enabled === true
                    width: parent.width
                    height: visible ? scheduleRow.implicitHeight + Design.spacingSm * 2 : 0

                    RowLayout {
                        id: scheduleRow
                        x: Design.spacingMd
                        y: Design.spacingSm
                        width: parent.width - Design.spacingMd * 2
                        spacing: Design.spacingSm

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: Design.spacingXs

                            Text {
                                text: I18n.tr("settings.lightStart")
                                color: panel.theme.colors.mutedForeground
                                font.family: Design.fontFamily
                                font.pixelSize: Design.fontSizeXs
                            }

                            SearchField {
                                id: lightStart
                                Layout.fillWidth: true
                                theme: panel.theme
                                text: Design.safeText(panel.schedule.lightStart, "07:00")
                                iconName: "lightTheme"
                                placeholderText: "07:00"
                                clearButtonEnabled: false
                                tabTarget: darkStart
                                backtabTarget: appearance
                                onKeyPressed: event => {
                                    if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
                                        panel.saveSchedule()
                                        event.accepted = true
                                    }
                                }
                            }
                        }

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: Design.spacingXs

                            Text {
                                text: I18n.tr("settings.darkStart")
                                color: panel.theme.colors.mutedForeground
                                font.family: Design.fontFamily
                                font.pixelSize: Design.fontSizeXs
                            }

                            SearchField {
                                id: darkStart
                                Layout.fillWidth: true
                                theme: panel.theme
                                text: Design.safeText(panel.schedule.darkStart, "18:00")
                                iconName: "night"
                                placeholderText: "18:00"
                                clearButtonEnabled: false
                                tabTarget: saveButton
                                backtabTarget: lightStart
                                onKeyPressed: event => {
                                    if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
                                        panel.saveSchedule()
                                        event.accepted = true
                                    }
                                }
                            }
                        }

                        ShellButton {
                            id: saveButton
                            Layout.alignment: Qt.AlignBottom
                            theme: panel.theme
                            text: I18n.tr("settings.save")
                            compact: true
                            iconName: "check"
                            onClicked: panel.saveSchedule()
                        }
                    }
                }

                Text {
                    visible: panel.schedule.enabled && panel.feedback.length > 0
                    x: Design.spacingMd
                    width: parent.width - Design.spacingMd * 2
                    height: visible ? implicitHeight + Design.spacingSm : 0
                    text: panel.feedback
                    color: panel.feedback === I18n.tr("settings.saved") ? panel.theme.colors.accent : panel.theme.colors.error
                    font.family: Design.fontFamily
                    font.pixelSize: Design.fontSizeXs
                    elide: Text.ElideRight
                }

                PaletteChoice {
                    id: palette
                    width: parent.width
                    color: "transparent"
                    theme: panel.theme
                    label: I18n.tr("settings.palette")
                    status: panel.controller.appliedThemePalette !== panel.controller.themePalette ? I18n.tr("settings.applying") : ""
                    options: panel.controller.themePalettes
                    catalog: panel.controller.paletteCatalog
                    variant: panel.controller.lightTheme ? "light" : "dark"
                    value: panel.controller.themePalette
                    onChanged: value => panel.controller.setThemePalette(value)
                }

                DiscreteLevelPill {
                    id: temperature
                    width: parent.width
                    color: "transparent"
                    enabled: panel.controller.themePalette === "wallpaper"
                    opacity: enabled ? 1 : .45
                    theme: panel.theme
                    label: I18n.tr("settings.whiteTemperature")
                    iconName: "whiteTemperature"
                    options: [I18n.tr("settings.temperatureNeutral"), I18n.tr("settings.temperatureSlight"), I18n.tr("settings.temperatureSoft"), I18n.tr("settings.temperatureMild"), I18n.tr("settings.temperatureWarm"), I18n.tr("settings.temperatureRich"), I18n.tr("settings.temperatureAmber")]
                    value: panel.controller.whiteTemperature
                    onChanged: value => panel.controller.setWhiteTemperature(value)
                }
            }

            SettingCard {
                Layout.fillWidth: true
                theme: panel.theme
                title: I18n.tr("settings.sectionStyle")

                DiscreteLevelPill {
                    id: opacity
                    width: parent.width
                    color: "transparent"
                    theme: panel.theme
                    label: I18n.tr("settings.surfaceOpacity")
                    iconName: "opacity"
                    options: [I18n.tr("settings.opacitySolid"), I18n.tr("settings.opacityFirm"), I18n.tr("settings.opacitySoft"), I18n.tr("settings.opacityMild"), I18n.tr("settings.opacityGlass"), I18n.tr("settings.opacityClear"), I18n.tr("settings.opacityAiry")]
                    value: panel.controller.surfaceOpacityIndex
                    onChanged: value => panel.controller.setSurfaceOpacityPreset(value)
                }

                DiscreteLevelPill {
                    id: corners
                    width: parent.width
                    color: "transparent"
                    theme: panel.theme
                    label: I18n.tr("settings.cornerRadius")
                    iconName: "roundedCorner"
                    options: [I18n.tr("settings.radiusSquare"), I18n.tr("settings.radiusSharp"), I18n.tr("settings.radiusCrisp"), I18n.tr("settings.radiusDefault"), I18n.tr("settings.radiusSoft"), I18n.tr("settings.radiusRound"), I18n.tr("settings.radiusPill")]
                    value: panel.controller.cornerRadiusPreset
                    onChanged: value => panel.controller.setCornerRadiusPreset(value)
                }

                DiscreteLevelPill {
                    id: blur
                    width: parent.width
                    color: "transparent"
                    theme: panel.theme
                    label: I18n.tr("settings.blur")
                    iconName: "blur"
                    options: [I18n.tr("settings.blurOff"), I18n.tr("settings.blurFaint"), I18n.tr("settings.blurSoft"), I18n.tr("settings.blurMedium"), I18n.tr("settings.blurDefault"), I18n.tr("settings.blurStrong"), I18n.tr("settings.blurHeavy")]
                    value: panel.controller.blurPreset
                    onChanged: value => panel.controller.setBlurPreset(value)
                }
            }

            SettingCard {
                Layout.fillWidth: true
                theme: panel.theme
                title: I18n.tr("settings.sectionWindows")

                AppearanceChoice {
                    id: layout
                    width: parent.width
                    inline: true
                    theme: panel.theme
                    label: I18n.tr("settings.layout")
                    iconName: "layout"
                    options: [I18n.tr("settings.layoutScrolling"), I18n.tr("settings.layoutDwindle")]
                    value: Math.max(0, panel.controller.normalLayouts.indexOf(panel.controller.normalLayout))
                    onChanged: value => panel.controller.setNormalLayout(panel.controller.normalLayouts[value])
                }

                DiscreteLevelPill {
                    id: windowBorders
                    width: parent.width
                    color: "transparent"
                    theme: panel.theme
                    label: I18n.tr("settings.windowBorders")
                    iconName: "borderOutside"
                    options: [I18n.tr("settings.gapsNone"), I18n.tr("settings.borderHairline"), I18n.tr("settings.borderThin"), I18n.tr("settings.borderMedium"), I18n.tr("settings.borderThick"), I18n.tr("settings.borderBold"), I18n.tr("settings.borderHeavy")]
                    value: panel.controller.borderPreset
                    onChanged: value => panel.controller.setBorderPreset(value)
                }

                DiscreteLevelPill {
                    id: windowGaps
                    width: parent.width
                    color: "transparent"
                    theme: panel.theme
                    label: I18n.tr("settings.windowGaps")
                    iconName: "grid"
                    options: [I18n.tr("settings.gapsNone"), I18n.tr("settings.gapsTiny"), I18n.tr("settings.gapsSmall"), I18n.tr("settings.gapsDefault"), I18n.tr("settings.gapsRoomy"), I18n.tr("settings.gapsLarge"), I18n.tr("settings.gapsHuge")]
                    value: panel.controller.gapsPreset
                    onChanged: value => panel.controller.setGapsPreset(value)
                }
            }

            SettingCard {
                Layout.fillWidth: true
                theme: panel.theme
                title: I18n.tr("settings.sectionShadows")

                SwitchRow {
                    id: windowShadows
                    width: parent.width
                    theme: panel.theme
                    label: I18n.tr("settings.windowShadows")
                    iconName: "apps"
                    checked: panel.controller.windowShadows
                    onToggled: panel.controller.setWindowShadows(!panel.controller.windowShadows)
                }

                SwitchRow {
                    id: barShadow
                    width: parent.width
                    theme: panel.theme
                    label: I18n.tr("settings.barShadow")
                    iconName: "dockTop"
                    checked: panel.controller.barShadow
                    onToggled: panel.controller.setBarShadow(!panel.controller.barShadow)
                }

                DiscreteLevelPill {
                    id: shadowSpread
                    width: parent.width
                    color: "transparent"
                    theme: panel.theme
                    label: I18n.tr("settings.shadowSpread")
                    iconName: "shadow"
                    options: [I18n.tr("settings.spreadTight"), I18n.tr("settings.spreadClose"), I18n.tr("settings.spreadSoft"), I18n.tr("settings.spreadDefault"), I18n.tr("settings.spreadWide"), I18n.tr("settings.spreadBroad"), I18n.tr("settings.spreadHuge")]
                    value: panel.controller.shadowPreset
                    onChanged: value => panel.controller.setShadowPreset(value)
                }
            }

            SettingCard {
                Layout.fillWidth: true
                theme: panel.theme
                title: I18n.tr("settings.sectionNotifications")

                AppearanceChoice {
                    id: notificationAlign
                    width: parent.width
                    inline: true
                    theme: panel.theme
                    label: I18n.tr("settings.notificationAlign")
                    iconName: "alignCenter"
                    options: [I18n.tr("settings.notificationLeft"), I18n.tr("settings.notificationCenter"), I18n.tr("settings.notificationRight")]
                    value: Math.max(0, Design.notificationAlignments.indexOf(panel.controller.notificationAlign))
                    onChanged: value => panel.controller.setNotificationAlign(Design.notificationAlignments[value])
                }

                AppearanceChoice {
                    id: notificationPosition
                    width: parent.width
                    inline: true
                    theme: panel.theme
                    label: I18n.tr("settings.notificationPosition")
                    iconName: "dockTop"
                    options: [I18n.tr("settings.edgeTop"), I18n.tr("settings.edgeBottom")]
                    value: Math.max(0, Design.notificationPositions.indexOf(panel.controller.notificationPosition))
                    onChanged: value => panel.controller.setNotificationPosition(Design.notificationPositions[value])
                }

                DiscreteLevelPill {
                    id: notificationSize
                    width: parent.width
                    color: "transparent"
                    theme: panel.theme
                    label: I18n.tr("settings.notificationSize")
                    iconName: "expandHorizontal"
                    options: [I18n.tr("settings.sizeCompact"), I18n.tr("settings.sizeSmall"), I18n.tr("settings.sizeDefault"), I18n.tr("settings.sizeLarge"), I18n.tr("settings.sizeHuge")]
                    value: panel.controller.notificationSize
                    onChanged: value => panel.controller.setNotificationSize(value)
                }

                ShellButton {
                    id: notificationTest
                    width: parent.width
                    theme: panel.theme
                    text: I18n.tr("settings.notificationTest")
                    iconName: "notification"
                    onClicked: panel.controller.sendTestNotification()
                }
            }

            SettingCard {
                Layout.fillWidth: true
                theme: panel.theme
                title: I18n.tr("settings.sectionAnimations")

                AppearanceChoice {
                    id: animationPack
                    width: parent.width
                    inline: true
                    theme: panel.theme
                    label: I18n.tr("settings.animationPack")
                    iconName: "tune"
                    options: [I18n.tr("settings.packAtomsk"), I18n.tr("settings.packSnappy"), I18n.tr("settings.packPlayful"), I18n.tr("settings.packFluid"), I18n.tr("settings.packMinimal")]
                    value: Math.max(0, panel.animationPackOrder.indexOf(panel.controller.animationPack))
                    onChanged: value => panel.controller.setAnimationPack(panel.animationPackOrder[value])
                }

                AppearanceChoice {
                    id: animationSpeed
                    width: parent.width
                    inline: true
                    theme: panel.theme
                    label: I18n.tr("settings.animationSpeed")
                    iconName: "speedometer"
                    options: [I18n.tr("settings.speedOff"), I18n.tr("settings.speedFast"), I18n.tr("settings.speedDefault"), I18n.tr("settings.speedRelaxed")]
                    value: panel.controller.animationPreset
                    onChanged: value => panel.controller.setAnimationPreset(value)
                }

                SwitchRow {
                    id: windowAnimations
                    width: parent.width
                    theme: panel.theme
                    label: I18n.tr("settings.windowAnimations")
                    iconName: "animation"
                    checked: panel.controller.windowAnimations
                    onToggled: panel.controller.setWindowAnimations(!panel.controller.windowAnimations)
                }
            }

            SettingCard {
                Layout.fillWidth: true
                theme: panel.theme
                title: I18n.tr("settings.sectionBar")

                AppearanceChoice {
                    id: barEdge
                    width: parent.width
                    inline: true
                    theme: panel.theme
                    label: I18n.tr("settings.barPosition")
                    iconName: "dockTop"
                    options: [I18n.tr("settings.edgeTop"), I18n.tr("settings.edgeBottom"), I18n.tr("settings.edgeLeft"), I18n.tr("settings.edgeRight")]
                    value: Math.max(0, Design.barEdges.indexOf(panel.controller.barEdge))
                    onChanged: value => panel.controller.setBarEdge(Design.barEdges[value])
                }

                AppearanceChoice {
                    id: barAlign
                    width: parent.width
                    inline: true
                    theme: panel.theme
                    label: I18n.tr("settings.barAlignment")
                    iconName: "alignCenter"
                    options: [I18n.tr("settings.alignStart"), I18n.tr("settings.alignCenter"), I18n.tr("settings.alignEnd")]
                    value: Math.max(0, Design.barAlignments.indexOf(panel.controller.barAlign))
                    onChanged: value => panel.controller.setBarAlign(Design.barAlignments[value])
                }

                AppearanceChoice {
                    id: barWidth
                    width: parent.width
                    inline: true
                    enabled: panel.vertical || !panel.controller.barFill
                    opacity: enabled ? 1 : .45
                    theme: panel.theme
                    label: I18n.tr("settings.barWidth")
                    iconName: "expandHorizontal"
                    options: panel.vertical ? [I18n.tr("settings.thicknessSlim"), I18n.tr("settings.thicknessDefault"), I18n.tr("settings.thicknessTall"), I18n.tr("settings.thicknessTallest")] : [I18n.tr("settings.lengthShort"), I18n.tr("settings.lengthDefault"), I18n.tr("settings.lengthLong"), I18n.tr("settings.lengthLongest")]
                    value: panel.vertical ? panel.controller.bar.thicknessPreset : panel.controller.bar.lengthPreset
                    onChanged: value => panel.vertical ? panel.controller.setBarThickness(value) : panel.controller.setBarLength(value)
                }

                AppearanceChoice {
                    id: barHeight
                    width: parent.width
                    inline: true
                    enabled: !panel.vertical || !panel.controller.barFill
                    opacity: enabled ? 1 : .45
                    theme: panel.theme
                    label: I18n.tr("settings.barHeight")
                    iconName: "expandVertical"
                    options: panel.vertical ? [I18n.tr("settings.lengthShort"), I18n.tr("settings.lengthDefault"), I18n.tr("settings.lengthLong"), I18n.tr("settings.lengthLongest")] : [I18n.tr("settings.thicknessSlim"), I18n.tr("settings.thicknessDefault"), I18n.tr("settings.thicknessTall"), I18n.tr("settings.thicknessTallest")]
                    value: panel.vertical ? panel.controller.bar.lengthPreset : panel.controller.bar.thicknessPreset
                    onChanged: value => panel.vertical ? panel.controller.setBarLength(value) : panel.controller.setBarThickness(value)
                }

                AppearanceChoice {
                    id: barMargin
                    width: parent.width
                    inline: true
                    enabled: !panel.controller.barFill
                    opacity: enabled ? 1 : .45
                    theme: panel.theme
                    label: I18n.tr("settings.barMargin")
                    iconName: "margin"
                    options: [I18n.tr("settings.gapsNone"), I18n.tr("settings.gapsSmall"), I18n.tr("settings.gapsDefault"), I18n.tr("settings.gapsLarge")]
                    value: panel.controller.bar.marginPreset
                    onChanged: value => panel.controller.setBarMargin(value)
                }

                SwitchRow {
                    id: barFill
                    width: parent.width
                    theme: panel.theme
                    label: panel.vertical ? I18n.tr("settings.barFillVertical") : I18n.tr("settings.barFill")
                    iconName: "fullscreen"
                    checked: panel.controller.barFill
                    onToggled: panel.controller.setBarFill(!panel.controller.barFill)
                }

                SwitchRow {
                    id: barHooks
                    width: parent.width
                    theme: panel.theme
                    label: I18n.tr("settings.barHooks")
                    iconName: "roundedCorner"
                    checked: panel.controller.barHooks
                    onToggled: panel.controller.setBarHooks(!panel.controller.barHooks)
                }

                Text {
                    x: Design.spacingMd
                    width: parent.width - Design.spacingMd * 2
                    text: I18n.tr("settings.barHooksHint")
                    color: panel.theme.colors.mutedForeground
                    font.family: Design.fontFamily
                    font.pixelSize: Design.fontSizeXs
                    wrapMode: Text.WordWrap
                }

                Text {
                    x: Design.spacingMd
                    width: parent.width - Design.spacingMd * 2
                    height: 32
                    text: I18n.tr("settings.barShown")
                    color: panel.theme.colors.mutedForeground
                    font.family: Design.fontFamily
                    font.pixelSize: Design.fontSizeXs
                    font.weight: Design.fontWeightMedium
                    verticalAlignment: Text.AlignBottom
                }

                Text {
                    x: Design.spacingMd
                    width: parent.width - Design.spacingMd * 2
                    text: I18n.tr("settings.reorderHint")
                    color: panel.theme.colors.mutedForeground
                    font.family: Design.fontFamily
                    font.pixelSize: Design.fontSizeXs
                    wrapMode: Text.WordWrap
                }

                Item {
                    width: parent.width
                    height: barOrder.implicitHeight + Design.spacingMd

                    ReorderChips {
                        id: barOrder
                        x: Design.spacingMd
                        y: Design.spacingXs
                        width: parent.width - Design.spacingMd * 2
                        theme: panel.theme
                        entries: panel.barEntryMap
                        zones: panel.barZones
                        activeOf: name => panel.controller.barItems[name]
                        availableOf: name => name !== "battery" || panel.controller.system.battery.available
                        onToggled: name => panel.controller.setBarItem(name, !panel.controller.barItems[name])
                        onMoved: (name, zone, index) => panel.controller.moveBarItem(name, zone, index)
                    }
                }
            }

            SettingCard {
                Layout.fillWidth: true
                theme: panel.theme
                title: I18n.tr("settings.sectionWidgets")

                Item {
                    width: parent.width
                    height: allWidgets.height + Design.spacingSm

                    ToggleChip {
                        id: allWidgets
                        x: Design.spacingMd
                        y: Design.spacingXs
                        theme: panel.theme
                        label: I18n.tr("settings.widgetsAll")
                        iconName: "widgets"
                        prominent: true
                        active: panel.controller.allWidgetsEnabled
                        onClicked: panel.controller.setAllWidgets(!panel.controller.allWidgetsEnabled)
                    }
                }

                Text {
                    x: Design.spacingMd
                    width: parent.width - Design.spacingMd * 2
                    text: I18n.tr("settings.reorderHint")
                    color: panel.theme.colors.mutedForeground
                    font.family: Design.fontFamily
                    font.pixelSize: Design.fontSizeXs
                    wrapMode: Text.WordWrap
                }

                Item {
                    width: parent.width
                    height: widgetOrder.implicitHeight + Design.spacingMd

                    ReorderChips {
                        id: widgetOrder
                        x: Design.spacingMd
                        y: Design.spacingXs
                        width: parent.width - Design.spacingMd * 2
                        theme: panel.theme
                        entries: panel.widgetEntryMap
                        zones: panel.widgetZones
                        activeOf: name => panel.controller.widgetEnabled(name)
                        onToggled: name => panel.controller.setWidgetEnabled(name, !panel.controller.widgetEnabled(name))
                        onMoved: (name, zone, index) => panel.controller.moveWidget(name, Number(zone), index)
                    }
                }
            }
        }
    }
}
