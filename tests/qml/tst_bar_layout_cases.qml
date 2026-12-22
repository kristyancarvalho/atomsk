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

    function test_the_bar_configuration_carries_a_valid_layout() {
        compare(JSON.stringify(Design.barConfig(null).layout), JSON.stringify(Cases.data.default))
        compare(JSON.stringify(Design.barConfig({ bar: { layout: { start: ["clock"] } } }).layout.start), JSON.stringify(["clock", "workspaces", "media"]))
    }
}
