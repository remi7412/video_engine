import test from "node:test";
import assert from "node:assert/strict";
import { getActivePillWord } from "../src/utils/captionHelpers.ts";

const SAMPLE_CAPTIONS = [
    { word: "Teen", startFrame: 3, endFrame: 15 },
    { word: "AI", startFrame: 15, endFrame: 27 },
    { word: "tools", startFrame: 35, endFrame: 50 },
    { word: "free", startFrame: 62, endFrame: 78 },
];

test("getActivePillWord returns null for empty captions or before first word", () => {
    assert.equal(getActivePillWord([], 0), null);
    assert.equal(getActivePillWord(SAMPLE_CAPTIONS, 0), null);
    assert.equal(getActivePillWord(SAMPLE_CAPTIONS, 2), null);
});

test("getActivePillWord returns active word within its frame window", () => {
    assert.equal(getActivePillWord(SAMPLE_CAPTIONS, 3)?.word, "Teen");
    assert.equal(getActivePillWord(SAMPLE_CAPTIONS, 14)?.word, "Teen");
    assert.equal(getActivePillWord(SAMPLE_CAPTIONS, 15)?.word, "AI");
    assert.equal(getActivePillWord(SAMPLE_CAPTIONS, 35)?.word, "tools");
});

test("getActivePillWord holds previous word across pauses with zero flicker", () => {
    for (let f = 27; f < 35; f++) {
        assert.equal(
            getActivePillWord(SAMPLE_CAPTIONS, f)?.word,
            "AI",
            `Expected 'AI' to hold at pause frame ${f}`
        );
    }
    for (let f = 50; f < 62; f++) {
        assert.equal(
            getActivePillWord(SAMPLE_CAPTIONS, f)?.word,
            "tools",
            `Expected 'tools' to hold at pause frame ${f}`
        );
    }
});

test("getActivePillWord holds final word cleanly after last endFrame", () => {
    assert.equal(getActivePillWord(SAMPLE_CAPTIONS, 78)?.word, "free");
    assert.equal(getActivePillWord(SAMPLE_CAPTIONS, 120)?.word, "free");
});
