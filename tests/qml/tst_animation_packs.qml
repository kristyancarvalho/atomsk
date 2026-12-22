import QtQuick
import QtTest
import "harness"

TestCase {
    id: test
    name: "AnimationPacks"
    when: windowShown

    function easing(name) {
        return Easing[name]
    }

    function test_every_pack_is_applied_to_the_design_tokens() {
        Design.animationScale = 1
        for (const pack of Packs.data) {
            Design.applyAnimationPack(pack)
            compare(Design.easingEnter, easing(pack.shell.easing.enter), pack.id + " enter")
            compare(Design.easingExit, easing(pack.shell.easing.exit), pack.id + " exit")
            compare(Design.easingMorph, easing(pack.shell.easing.morph), pack.id + " morph")
            compare(Design.easingMove, easing(pack.shell.easing.move), pack.id + " move")
            compare(Design.easingPanelMorph, easing(pack.shell.easing.panel), pack.id + " panel")
            compare(Design.panelMorphOvershoot, pack.shell.overshoot, pack.id + " overshoot")
            compare(Design.cardOvershoot, pack.shell.cardOvershoot, pack.id + " card overshoot")
            compare(Design.animationInstant, pack.shell.durations.instant, pack.id + " instant")
            compare(Design.animationFast, pack.shell.durations.fast, pack.id + " fast")
            compare(Design.animationMorph, pack.shell.durations.morph, pack.id + " morph duration")
            compare(Design.morphStyle, pack.shell.morphStyle, pack.id + " style")
        }
    }

    function test_the_speed_scale_multiplies_the_pack_durations() {
        Design.applyAnimationPack(Packs.data[2])
        Design.animationScale = 1.6
        compare(Design.animationFast, Math.round(Packs.data[2].shell.durations.fast * 1.6))
        Design.animationScale = 0
        compare(Design.animationMorph, 0)
        Design.animationScale = 1
    }

    function test_a_missing_or_broken_pack_falls_back_to_the_atomsk_values() {
        const broken = { shell: { easing: { enter: "Bounce", panel: 7 }, durations: { instant: -1, fast: "slow", morph: 1.5 }, overshoot: -2, cardOvershoot: "x", morphStyle: "spin" } }
        for (const pack of [undefined, null, {}, broken]) {
            Design.applyAnimationPack(Packs.data[1])
            Design.applyAnimationPack(pack)
            compare(Design.easingEnter, Easing.OutQuart)
            compare(Design.easingExit, Easing.InCubic)
            compare(Design.easingMove, Easing.InOutCubic)
            compare(Design.easingPanelMorph, Easing.OutBack)
            compare(Design.panelMorphOvershoot, 0.8)
            compare(Design.cardOvershoot, 0.35)
            compare(Design.animationFast, 110)
            compare(Design.animationMorph, 150)
            compare(Design.morphStyle, "geometry")
        }
    }
}
