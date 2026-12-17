import type { CaptionPositionMode, CaptionWord, SlideMotion } from "../types";

export type DynamicCaptionGroup = {
    words: CaptionWord[];
    startFrame: number;
    endFrame: number;
    globalStartIndex: number;
};

export type DynamicRowState = {
    group: DynamicCaptionGroup;
    groupIndex: number;
    activeWordIndex: number;
    globalWordIndex: number;
};

const DYNAMIC_MAX_WORDS = 3;
const DYNAMIC_MAX_CHARS = 24;
const DYNAMIC_PAUSE_GAP_FRAMES = 15;
const DYNAMIC_COLORS = ["#FFE600", "#00F0FF", "#FF4D6D", "#A3FF12"] as const;
export const DYNAMIC_CAPTION_POSITIONS = ["56%", "66%", "73%", "61%"] as const;

/**
 * Return the active word for "pill" captions without flickering across speech pauses.
 * Holds the most recently started word until the next word begins.
 */
export function getActivePillWord(
    captions: CaptionWord[],
    frame: number
): CaptionWord | null {
    if (!captions.length) return null;

    let active: CaptionWord | null = null;
    for (const item of captions) {
        if (!item.word || !item.word.trim()) continue;
        if (frame >= item.startFrame) {
            active = item;
        } else {
            break;
        }
    }
    return active;
}

/**
 * Group WordBoundary tokens into compact 2-3 word single-row chunks for dynamic-row captions.
 */
export function buildDynamicRowGroups(captions: CaptionWord[]): DynamicCaptionGroup[] {
    const clean = captions.filter((w) => w.word && w.word.trim());
    if (!clean.length) return [];

    const groups: DynamicCaptionGroup[] = [];
    let chunk: CaptionWord[] = [];
    let chars = 0;
    let chunkStartIdx = 0;

    const flush = () => {
        if (!chunk.length) return;
        groups.push({
            words: chunk,
            startFrame: chunk[0].startFrame,
            endFrame: chunk[chunk.length - 1].endFrame,
            globalStartIndex: chunkStartIdx,
        });
        chunkStartIdx += chunk.length;
        chunk = [];
        chars = 0;
    };

    for (const item of clean) {
        const text = item.word.trim();
        const prev = chunk[chunk.length - 1];
        const gap = prev ? item.startFrame - prev.endFrame : 0;
        const nextChars = chars + (chunk.length ? 1 : 0) + text.length;

        if (
            chunk.length >= DYNAMIC_MAX_WORDS ||
            (chunk.length > 0 && gap > DYNAMIC_PAUSE_GAP_FRAMES) ||
            (chunk.length >= 2 && nextChars > DYNAMIC_MAX_CHARS)
        ) {
            flush();
        }

        chunk.push({ ...item, word: text });
        chars += (chunk.length > 1 ? 1 : 0) + text.length;

        if (chunk.length >= 2 && /[.!?]$/.test(text)) {
            flush();
        }
    }

    flush();
    return groups;
}

/**
 * Return active 2-3 word group and active word index with zero pause flickering.
 */
export function getActiveDynamicRowState(
    groups: DynamicCaptionGroup[],
    frame: number
): DynamicRowState | null {
    if (!groups.length || frame < groups[0].startFrame) {
        return null;
    }

    let groupIndex = 0;
    for (let i = 0; i < groups.length; i++) {
        if (frame >= groups[i].startFrame) {
            groupIndex = i;
        } else {
            break;
        }
    }

    const group = groups[groupIndex];
    let activeWordIndex = 0;
    for (let j = 0; j < group.words.length; j++) {
        if (frame >= group.words[j].startFrame) {
            activeWordIndex = j;
        } else {
            break;
        }
    }

    return {
        group,
        groupIndex,
        activeWordIndex,
        globalWordIndex: group.globalStartIndex + activeWordIndex,
    };
}

/**
 * Rotate active word highlight color across yellow, cyan, coral-pink, and lime.
 */
export function getDynamicHighlightColor(globalWordIndex: number): string {
    return DYNAMIC_COLORS[Math.abs(globalWordIndex) % DYNAMIC_COLORS.length];
}

/**
 * Alternate slight kinetic tilt (-2deg / +2deg) across words.
 */
export function getDynamicTiltDegrees(globalWordIndex: number): number {
    return Math.abs(globalWordIndex) % 2 === 0 ? -2 : 2;
}

/**
 * Return dynamic center-lower vertical zone or fixed fallback position.
 */
export function getDynamicCaptionPosition(
    groupIndex: number,
    mode: CaptionPositionMode = "dynamic",
    fallbackY?: string | number
): string {
    if (mode === "fixed") {
        if (typeof fallbackY === "number") return `${fallbackY}px`;
        return fallbackY || "62%";
    }
    return DYNAMIC_CAPTION_POSITIONS[
        Math.abs(groupIndex) % DYNAMIC_CAPTION_POSITIONS.length
    ];
}

/**
 * Smoothly interpolate dynamic vertical percentage between consecutive caption groups.
 */
export function interpolateDynamicPositionPct(
    groupIndex: number,
    mode: CaptionPositionMode = "dynamic",
    transitionProgress: number = 1,
    fallbackY?: string | number
): string {
    if (mode === "fixed") {
        return getDynamicCaptionPosition(groupIndex, "fixed", fallbackY);
    }
    const targetStr = getDynamicCaptionPosition(groupIndex, "dynamic");
    if (groupIndex <= 0) return targetStr;

    const prevStr = getDynamicCaptionPosition(groupIndex - 1, "dynamic");
    const prevNum = Number.parseFloat(prevStr);
    const targetNum = Number.parseFloat(targetStr);
    const p = Math.max(0, Math.min(1, transitionProgress));
    const current = prevNum + (targetNum - prevNum) * p;
    return `${Math.round(current * 100) / 100}%`;
}

/**
 * Compute zoom scale factor for slide motion keyframes using normalized progress and spring value.
 */
export function computeMotionScaleFromProgress(
    motion: SlideMotion | undefined,
    progress: number,
    punchSpringValue: number
): number {
    const p = Math.max(0, Math.min(1, progress));
    const sp = Math.max(0, Math.min(1, punchSpringValue));

    switch (motion) {
        case "zoom-in":
            return 1.0 + 0.14 * p;
        case "zoom-out":
            return 1.0 + 0.14 * (1.0 - p);
        case "punch":
            return 1.0 + 0.14 * (1.0 - sp);
        case "none":
        default:
            return 1.0;
    }
}

/**
 * Compose baseVideo crop scale, vertical Y offset, and dynamic motion scale.
 */
export function computeBaseVideoTransform(
    baseScale: number | undefined,
    offsetY: number | undefined,
    motionScale: number = 1
): string {
    const scale = (baseScale && baseScale > 0 ? baseScale : 1) * motionScale;
    const y = offsetY ?? 0;
    return `translateY(${y}px) scale(${scale})`;
}

/**
 * Resolve channel branding without forcing default Taskeen AIOps handle when explicitly cleared.
 */
export function resolveChannelBranding(branding: {
    channelName?: string;
    channelHandle?: string;
    channelTagline?: string;
}): { channelName: string; channelHandle: string; channelTagline: string } {
    const hasExplicitHandle = branding.channelHandle !== undefined;
    const handle = hasExplicitHandle
        ? branding.channelHandle!.trim()
        : "@taskeen_aiops";

    if (hasExplicitHandle && handle === "") {
        return {
            channelName: (branding.channelName ?? "").trim(),
            channelHandle: "",
            channelTagline: (branding.channelTagline ?? "").trim(),
        };
    }

    return {
        channelName: (branding.channelName ?? "Taskeen AIOps").trim(),
        channelHandle: handle || "@taskeen_aiops",
        channelTagline: (branding.channelTagline ?? "BUILD AI SYSTEMS THAT WORK").trim(),
    };
}
