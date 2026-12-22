import QtQuick
import QtTest
import "harness"

TestCase {
    name: "BarLayoutCases"
    when: windowShown

    function test_normalization_matches_the_shared_cases() {
        for (const item of Cases.data.normalize) compare(JSON.stringify(Design.normalizeBarLayout(item.input)), JSON.stringify(item.expected), item.name)
    }

    function test_moves_match_the_shared_cases() {
        for (const item of Cases.data.move) compare(JSON.stringify(Design.moveInBarLayout(item.layout, item.item, item.zone, item.index)), JSON.stringify(item.expected), item.name)
    }

    function test_widget_columns_match_the_shared_cases() {
        for (const item of Cases.data.widgetNormalize) compare(JSON.stringify(Design.normalizeWidgetColumns(item.input)), JSON.stringify(item.expected), item.name)
        for (const item of Cases.data.widgetMove) compare(JSON.stringify(Design.moveInWidgetColumns(item.layout, item.item, item.column, item.index)), JSON.stringify(item.expected), item.name)
    }

    function test_clock_and_weather_neighbors_share_a_row() {
        compare(JSON.stringify(Design.widgetColumnSlots(["clock", "weather", "system"])), JSON.stringify([{ key: "time", clock: true, weather: true }, { key: "system" }]))
        compare(JSON.stringify(Design.widgetColumnSlots(["weather", "clock"])), JSON.stringify([{ key: "time", clock: true, weather: true }]))
        compare(JSON.stringify(Design.widgetColumnSlots(["clock", "system", "weather"])), JSON.stringify([{ key: "time", clock: true, weather: false }, { key: "system" }, { key: "time", clock: false, weather: true }]))
    }

    function test_the_bar_configuration_carries_a_valid_layout() {
        compare(JSON.stringify(Design.barConfig(null).layout), JSON.stringify(Cases.data.default))
        compare(JSON.stringify(Design.barConfig({ bar: { layout: { start: ["clock"] } } }).layout.start), JSON.stringify(["clock", "workspaces", "media"]))
    }
}
