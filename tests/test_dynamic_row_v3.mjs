import test from "node:test";
import assert from "node:assert/strict";
import {
    DYNAMIC_CAPTION_POSITIONS,
    getDynamicHighlightColor,
    getDynamicTiltDegrees,
    getDynamicCaptionPosition,
    interpolateDynamicPositionPct,
} from "../src/utils/captionHelpers.ts";

test("getDynamicHighlightColor rotates across 4 viral highlight colors", () => {
    assert.equal(getDynamicHighlightColor(0), "#FFE600");
    assert.equal(getDynamicHighlightColor(1), "#00F0FF");
    assert.equal(getDynamicHighlightColor(2), "#FF4D6D");
    assert.equal(getDynamicHighlightColor(3), "#A3FF12");
    assert.equal(getDynamicHighlightColor(4), "#FFE600");
});

test("getDynamicTiltDegrees alternates between -2 and +2 degrees", () => {
    assert.equal(getDynamicTiltDegrees(0), -2);
    assert.equal(getDynamicTiltDegrees(1), 2);
    assert.equal(getDynamicTiltDegrees(2), -2);
    assert.equal(getDynamicTiltDegrees(3), 2);
});

test("getDynamicCaptionPosition cycles safe zones in dynamic mode and respects fixed mode", () => {
    assert.deepEqual([...DYNAMIC_CAPTION_POSITIONS], ["56%", "66%", "73%", "61%"]);
    assert.equal(getDynamicCaptionPosition(0, "dynamic"), "56%");
    assert.equal(getDynamicCaptionPosition(1, "dynamic"), "66%");
    assert.equal(getDynamicCaptionPosition(2, "dynamic"), "73%");
    assert.equal(getDynamicCaptionPosition(3, "dynamic"), "61%");
    assert.equal(getDynamicCaptionPosition(4, "dynamic"), "56%");

    assert.equal(getDynamicCaptionPosition(2, "fixed", "64%"), "64%");
    assert.equal(getDynamicCaptionPosition(2, "fixed"), "62%");
});

test("interpolateDynamicPositionPct smoothly transitions between group positions", () => {
    assert.equal(interpolateDynamicPositionPct(0, "dynamic", 0.5), "56%");
    assert.equal(interpolateDynamicPositionPct(1, "dynamic", 0), "56%");
    assert.equal(interpolateDynamicPositionPct(1, "dynamic", 0.5), "61%");
    assert.equal(interpolateDynamicPositionPct(1, "dynamic", 1), "66%");
    assert.equal(interpolateDynamicPositionPct(2, "fixed", 0.5, "64%"), "64%");
});
