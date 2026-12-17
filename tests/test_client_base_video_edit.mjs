import test from "node:test";
import assert from "node:assert/strict";
import {
    computeBaseVideoTransform,
    resolveChannelBranding,
} from "../src/utils/captionHelpers.ts";

test("computeBaseVideoTransform composes translateY and scale", () => {
    assert.equal(computeBaseVideoTransform(undefined, undefined, 1), "translateY(0px) scale(1)");
    assert.equal(
        computeBaseVideoTransform(1.12, 35, 1.0),
        "translateY(35px) scale(1.12)"
    );
    const zoomed = computeBaseVideoTransform(1.12, 35, 1.1);
    assert.ok(zoomed.startsWith("translateY(35px) scale(1.232"));
});

test("resolveChannelBranding preserves empty string for unbranded client edits", () => {
    assert.deepEqual(
        resolveChannelBranding({
            channelName: "",
            channelHandle: "",
            channelTagline: "",
        }),
        {
            channelName: "",
            channelHandle: "",
            channelTagline: "",
        }
    );

    assert.deepEqual(
        resolveChannelBranding({}),
        {
            channelName: "Taskeen AIOps",
            channelHandle: "@taskeen_aiops",
            channelTagline: "BUILD AI SYSTEMS THAT WORK",
        }
    );
});
