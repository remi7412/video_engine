import { CaptionWord } from "../types";

export type ReelPhaseBeat = {
    startFrame: number;
    endFrame: number;
    badge: string;
    accentColor: string;
};

export type AroundHeadCallout = {
    id: string;
    startFrame: number;
    endFrame: number;
    side: "left" | "right";
    top: number;
    label: string;
    sublabel?: string;
    icon: "grades" | "sparkles" | "check" | "multiply";
    accentColor: string;
    tiltDeg: number;
    showArrowDown?: boolean;
};

export type SkillTrackChip = {
    id: string;
    label: string;
    symbol: string;
    startFrame: number;
    endFrame: number;
    color: string;
    phase: 1 | 2;
};

export const FACT_FLUENCY_FPS = 30;
export const FACT_FLUENCY_DURATION_FRAMES = 786;

/**
 * Frame-accurate word timings aligned to the original spoken audio of the Fact Fluency Lab reel.
 */
export const FACT_FLUENCY_CAPTIONS: CaptionWord[] = [
    { word: "3rd,", startFrame: 2, endFrame: 10 },
    { word: "4th,", startFrame: 10, endFrame: 16 },
    { word: "5th", startFrame: 16, endFrame: 24 },
    { word: "grade", startFrame: 24, endFrame: 28 },
    { word: "teachers,", startFrame: 28, endFrame: 41 },
    { word: "I", startFrame: 41, endFrame: 44 },
    { word: "created", startFrame: 44, endFrame: 51 },
    { word: "a", startFrame: 51, endFrame: 54 },
    { word: "fact", startFrame: 54, endFrame: 62 },
    { word: "fluency", startFrame: 62, endFrame: 76 },
    { word: "website", startFrame: 76, endFrame: 87 },
    { word: "for", startFrame: 87, endFrame: 92 },
    { word: "those", startFrame: 92, endFrame: 101 },
    { word: "kids", startFrame: 101, endFrame: 105 },
    { word: "who", startFrame: 105, endFrame: 108 },
    { word: "have", startFrame: 108, endFrame: 113 },
    { word: "passed", startFrame: 113, endFrame: 125 },
    { word: "XtraMath", startFrame: 125, endFrame: 144 },
    { word: "and", startFrame: 144, endFrame: 156 },
    { word: "it", startFrame: 156, endFrame: 160 },
    { word: "starts", startFrame: 160, endFrame: 166 },
    { word: "with", startFrame: 166, endFrame: 169 },
    { word: "multiplication.", startFrame: 169, endFrame: 188 },
    { word: "Watch", startFrame: 188, endFrame: 195 },
    { word: "this.", startFrame: 195, endFrame: 214 },
    { word: "So", startFrame: 214, endFrame: 222 },
    { word: "for", startFrame: 222, endFrame: 227 },
    { word: "this", startFrame: 227, endFrame: 233 },
    { word: "website,", startFrame: 233, endFrame: 248 },
    { word: "you", startFrame: 248, endFrame: 254 },
    { word: "give", startFrame: 254, endFrame: 259 },
    { word: "your", startFrame: 259, endFrame: 263 },
    { word: "students", startFrame: 263, endFrame: 275 },
    { word: "a", startFrame: 275, endFrame: 279 },
    { word: "PIN", startFrame: 279, endFrame: 299 },
    { word: "and", startFrame: 299, endFrame: 305 },
    { word: "then", startFrame: 305, endFrame: 311 },
    { word: "you", startFrame: 311, endFrame: 314 },
    { word: "give", startFrame: 314, endFrame: 319 },
    { word: "them", startFrame: 319, endFrame: 323 },
    { word: "initial", startFrame: 323, endFrame: 336 },
    { word: "assessment.", startFrame: 336, endFrame: 359 },
    { word: "Here", startFrame: 359, endFrame: 368 },
    { word: "you", startFrame: 368, endFrame: 375 },
    { word: "have", startFrame: 375, endFrame: 390 },
    { word: "multiplication", startFrame: 390, endFrame: 413 },
    { word: "facts,", startFrame: 413, endFrame: 422 },
    { word: "division,", startFrame: 422, endFrame: 440 },
    { word: "but", startFrame: 440, endFrame: 449 },
    { word: "then", startFrame: 449, endFrame: 456 },
    { word: "we", startFrame: 456, endFrame: 459 },
    { word: "move", startFrame: 459, endFrame: 466 },
    { word: "on,", startFrame: 466, endFrame: 474 },
    { word: "we", startFrame: 474, endFrame: 477 },
    { word: "have", startFrame: 477, endFrame: 483 },
    { word: "mixed", startFrame: 483, endFrame: 499 },
    { word: "facts,", startFrame: 499, endFrame: 530 },
    { word: "fact", startFrame: 530, endFrame: 538 },
    { word: "families,", startFrame: 538, endFrame: 553 },
    { word: "factors,", startFrame: 553, endFrame: 571 },
    { word: "and", startFrame: 571, endFrame: 578 },
    { word: "then", startFrame: 578, endFrame: 585 },
    { word: "tens,", startFrame: 585, endFrame: 598 },
    { word: "hundreds,", startFrame: 598, endFrame: 607 },
    { word: "and", startFrame: 607, endFrame: 613 },
    { word: "thousands.", startFrame: 613, endFrame: 643 },
    { word: "We", startFrame: 643, endFrame: 646 },
    { word: "practice", startFrame: 646, endFrame: 652 },
    { word: "this", startFrame: 652, endFrame: 656 },
    { word: "daily", startFrame: 656, endFrame: 672 },
    { word: "for", startFrame: 672, endFrame: 679 },
    { word: "10", startFrame: 679, endFrame: 686 },
    { word: "to", startFrame: 686, endFrame: 691 },
    { word: "15", startFrame: 691, endFrame: 703 },
    { word: "minutes", startFrame: 703, endFrame: 715 },
    { word: "to", startFrame: 715, endFrame: 720 },
    { word: "help", startFrame: 720, endFrame: 727 },
    { word: "them", startFrame: 727, endFrame: 731 },
    { word: "with", startFrame: 731, endFrame: 738 },
    { word: "their", startFrame: 738, endFrame: 746 },
    { word: "fact", startFrame: 746, endFrame: 752 },
    { word: "fluency!", startFrame: 752, endFrame: 785 },
];

export const REEL_PHASE_BEATS: ReelPhaseBeat[] = [
    {
        startFrame: 0,
        endFrame: 234,
        badge: "3RD–5TH GRADE TEACHERS",
        accentColor: "#38BDF8",
    },
    {
        startFrame: 235,
        endFrame: 378,
        badge: "STEP 1 • STUDENT PIN + ASSESSMENT",
        accentColor: "#22C55E",
    },
    {
        startFrame: 379,
        endFrame: 523,
        badge: "STEP 2 • ADAPTIVE FACT TRACKS",
        accentColor: "#F59E0B",
    },
    {
        startFrame: 524,
        endFrame: 662,
        badge: "STEP 3 • ADVANCED FLUENCY",
        accentColor: "#A855F7",
    },
    {
        startFrame: 663,
        endFrame: 786,
        badge: "10–15 MIN DAILY HABIT",
        accentColor: "#EC4899",
    },
];

/**
 * Kinetic callout badges that pop in around the speaker's head during the opening hook (frames 0..234),
 * positioned strictly in the left/right margins beside her head so her face stays 100% clear.
 */
export const AROUND_HEAD_CALLOUTS: AroundHeadCallout[] = [
    {
        id: "grades",
        startFrame: 4,
        endFrame: 112,
        side: "left",
        top: 472,
        label: "3RD • 4TH • 5TH",
        sublabel: "GRADES",
        icon: "grades",
        accentColor: "#38BDF8",
        tiltDeg: -4,
    },
    {
        id: "fluency",
        startFrame: 54,
        endFrame: 158,
        side: "right",
        top: 468,
        label: "FACT FLUENCY",
        sublabel: "NEW WEBSITE",
        icon: "sparkles",
        accentColor: "#FACC15",
        tiltDeg: 3,
    },
    {
        id: "xtramath",
        startFrame: 112,
        endFrame: 234,
        side: "left",
        top: 668,
        label: "PASSED XTRAMATH?",
        sublabel: "NEXT LEVEL READY",
        icon: "check",
        accentColor: "#22C55E",
        tiltDeg: -3,
    },
    {
        id: "multiply",
        startFrame: 164,
        endFrame: 234,
        side: "right",
        top: 648,
        label: "× MULTIPLICATION",
        sublabel: "WATCH THIS",
        icon: "multiply",
        accentColor: "#FB7185",
        tiltDeg: 4,
        showArrowDown: true,
    },
];

export const SKILL_TRACK_CHIPS: SkillTrackChip[] = [
    {
        id: "mult",
        label: "Multiplication",
        symbol: "×",
        startFrame: 390,
        endFrame: 523,
        color: "#2DD4BF",
        phase: 1,
    },
    {
        id: "div",
        label: "Division",
        symbol: "÷",
        startFrame: 422,
        endFrame: 523,
        color: "#F472B6",
        phase: 1,
    },
    {
        id: "mixed",
        label: "Mixed Facts",
        symbol: "⇄",
        startFrame: 483,
        endFrame: 523,
        color: "#A3E635",
        phase: 1,
    },
    {
        id: "families",
        label: "Fact Families",
        symbol: "△",
        startFrame: 530,
        endFrame: 662,
        color: "#818CF8",
        phase: 2,
    },
    {
        id: "factors",
        label: "Factors",
        symbol: "⊞",
        startFrame: 553,
        endFrame: 662,
        color: "#84CC16",
        phase: 2,
    },
    {
        id: "powers10",
        label: "×10 / 100 / 1K",
        symbol: "⚡",
        startFrame: 585,
        endFrame: 662,
        color: "#FB923C",
        phase: 2,
    },
];
