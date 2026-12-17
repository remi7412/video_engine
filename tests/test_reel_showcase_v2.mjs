import test from "node:test";
import assert from "node:assert/strict";
import {
    buildDynamicRowGroups,
    getActiveDynamicRowState,
    getDynamicHighlightColor,
    computeMotionScaleFromProgress,
} from "../src/utils/captionHelpers.ts";

const CAPTIONS = [
    { word: "Three", startFrame: 3, endFrame: 12 },
    { word: "AI", startFrame: 12, endFrame: 21 },
    { word: "tools", startFrame: 21, endFrame: 30 },
    { word: "you", startFrame: 32, endFrame: 40 },
    { word: "must", startFrame: 40, endFrame: 48 },
    { word: "try.", startFrame: 48, endFrame: 60 },
    { word: "Start", startFrame: 80, endFrame: 92 }, // 20-frame pause gap
    { word: "today", startFrame: 92, endFrame: 105 },
];

test("buildDynamicRowGroups groups tokens into 2-3 word lines and respects pauses", () => {
    const groups = buildDynamicRowGroups(CAPTIONS);
    assert.equal(groups.length, 3);
    assert.deepEqual(
        groups.map((g) => g.words.map((w) => w.word)),
        [
            ["Three", "AI", "tools"],
            ["you", "must", "try."],
            ["Start", "today"],
        ]
    );
});

test("getActiveDynamicRowState tracks active word and holds cleanly across short pauses", () => {
    const groups = buildDynamicRowGroups(CAPTIONS);
    assert.equal(getActiveDynamicRowState(groups, 0), null);

    const s1 = getActiveDynamicRowState(groups, 14);
    assert.ok(s1);
    assert.equal(s1.groupIndex, 0);
    assert.equal(s1.activeWordIndex, 1);
    assert.equal(s1.globalWordIndex, 1);

    // Pause between frame 30 and 32 holds previous group's last word with zero flicker
    const sPause = getActiveDynamicRowState(groups, 31);
    assert.ok(sPause);
    assert.equal(sPause.groupIndex, 0);
    assert.equal(sPause.activeWordIndex, 2);

    const s3 = getActiveDynamicRowState(groups, 95);
    assert.ok(s3);
    assert.equal(s3.groupIndex, 2);
    assert.equal(s3.activeWordIndex, 1);
    assert.equal(s3.globalWordIndex, 7);
});

test("getDynamicHighlightColor rotates through yellow, cyan, coral-pink, and lime", () => {
    assert.equal(getDynamicHighlightColor(0), "#FFE600");
    assert.equal(getDynamicHighlightColor(1), "#00F0FF");
    assert.equal(getDynamicHighlightColor(2), "#FF4D6D");
    assert.equal(getDynamicHighlightColor(3), "#A3FF12");
});

test("computeMotionScaleFromProgress computes zoom-in, zoom-out, punch, and none", () => {
    assert.equal(computeMotionScaleFromProgress("none", 0.5, 0.5), 1.0);
    assert.equal(computeMotionScaleFromProgress("zoom-in", 0, 1), 1.0);
    assert.ok(Math.abs(computeMotionScaleFromProgress("zoom-in", 1, 1) - 1.14) < 1e-6);
    assert.ok(Math.abs(computeMotionScaleFromProgress("zoom-out", 0, 1) - 1.14) < 1e-6);
    assert.equal(computeMotionScaleFromProgress("zoom-out", 1, 1), 1.0);
    assert.ok(Math.abs(computeMotionScaleFromProgress("punch", 0, 0) - 1.14) < 1e-6);
    assert.equal(computeMotionScaleFromProgress("punch", 1, 1), 1.0);
});
