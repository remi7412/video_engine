
import React from "react";
import { spring, interpolate } from "remotion";
import {
    CaptionConfig,
    CaptionPositionMode,
    CaptionStyle,
    CaptionWord,
    SentenceCaption,
} from "../types";
import {
    buildDynamicRowGroups,
    getActiveDynamicRowState,
    getActivePillWord,
    getDynamicHighlightColor,
    getDynamicTiltDegrees,
    interpolateDynamicPositionPct,
} from "../utils/captionHelpers";
import { displayFont } from "../utils/fonts";

export type CaptionLine = {
    words: CaptionWord[];
    startFrame: number;
    endFrame: number;
    keywords?: string[];
};

const MAX_WORDS_PER_PHRASE = 3;
const MAX_PHRASE_CHARS = 22;
const PAUSE_GAP_FRAMES = 15;

export function buildCaptionLines(captions: CaptionWord[]): CaptionLine[] {
    const lines: CaptionLine[] = [];
    let words: CaptionWord[] = [];
    let chars = 0;

    const flush = () => {
        if (!words.length) return;
        lines.push({
            words,
            startFrame: words[0].startFrame,
            endFrame: words[words.length - 1].endFrame,
        });
        words = [];
        chars = 0;
    };

    for (const word of captions) {
        const value = word.word.trim();
        if (!value) continue;

        const previous = words[words.length - 1];
        const gap = previous ? word.startFrame - previous.endFrame : 0;
        const nextChars = chars + (words.length ? 1 : 0) + value.length;

        if (
            words.length >= MAX_WORDS_PER_PHRASE ||
            (words.length > 0 && gap > PAUSE_GAP_FRAMES) ||
            (words.length > 0 && nextChars > MAX_PHRASE_CHARS) ||
            value.length > 18
        ) {
            flush();
        }

        words.push(word);
        chars += (words.length > 1 ? 1 : 0) + value.length;

        if (value.length > 18) flush();
    }

    flush();
    return lines;
}

function buildSentenceCaptionLines(
    sentences: SentenceCaption[]
): CaptionLine[] {
    return sentences.map((sentence) => {
        const tokens = sentence.text.trim().split(/\s+/).filter(Boolean);
        const span = Math.max(1, sentence.endFrame - sentence.startFrame);
        const perWord = span / Math.max(1, tokens.length);

        return {
            words: tokens.map((word, index) => ({
                word,
                startFrame: Math.round(sentence.startFrame + index * perWord),
                endFrame: Math.round(
                    sentence.startFrame + (index + 1) * perWord
                ),
            })),
            startFrame: sentence.startFrame,
            endFrame: sentence.endFrame,
            keywords: sentence.keywords,
        };
    });
}

function normalize(value: string): string {
    return value.toLowerCase().replace(/[^a-z0-9]/g, "");
}

export const CaptionsOverlay: React.FC<{
    captions: CaptionWord[];
    sentenceCaptions?: SentenceCaption[];
    captionConfig?: CaptionConfig;
    captionStyle?: CaptionStyle;
    captionPositionMode?: CaptionPositionMode;
    captionY?: string | number;
    captionBackdrop?: boolean;
    frame: number;
    fps: number;
}> = ({
    captions,
    sentenceCaptions,
    captionConfig,
    captionStyle,
    captionPositionMode = "dynamic",
    captionY = "62%",
    captionBackdrop = false,
    frame,
    fps,
}) => {
        const resolvedStyle: CaptionStyle = captionStyle ?? captionConfig?.style ?? "stacked";
        const resolvedTop = typeof captionY === "number" ? `${captionY}px` : captionY || "62%";
        const mode = captionConfig?.mode ?? "word";
        const position = captionConfig?.position ?? "bottom";
        const globalKeywords = captionConfig?.emphasisKeywords ?? [];
        const highlightColor = captionConfig?.highlightColor ?? "#FACC15";

        const dynamicGroups = React.useMemo(() => {
            if (resolvedStyle !== "dynamic-row") return [];
            return buildDynamicRowGroups(captions);
        }, [resolvedStyle, captions]);

        const lines = React.useMemo(() => {
            if (resolvedStyle === "pill" || resolvedStyle === "dynamic-row") return [];
            if (mode === "sentence" && sentenceCaptions?.length) {
                return buildSentenceCaptionLines(sentenceCaptions);
            }
            return buildCaptionLines(captions);
        }, [resolvedStyle, mode, sentenceCaptions, captions]);

        if (resolvedStyle === "dynamic-row") {
            const state = getActiveDynamicRowState(dynamicGroups, frame);
            if (!state && !captionBackdrop) return null;

            const groupMoveSpring = state
                ? spring({
                      frame: Math.max(0, frame - state.group.startFrame),
                      fps,
                      config: { damping: 16, stiffness: 160, mass: 0.7 },
                  })
                : 1;
            const dynamicTop = state
                ? interpolateDynamicPositionPct(
                      state.groupIndex,
                      captionPositionMode,
                      groupMoveSpring,
                      captionY
                  )
                : resolvedTop;

            return (
                <>
                    {captionBackdrop && (
                        <div
                            style={{
                                position: "absolute",
                                top: "64%",
                                left: "50%",
                                transform: "translate(-50%, -50%)",
                                width: "88%",
                                minHeight: 150,
                                borderRadius: 24,
                                backgroundColor: "rgba(5, 8, 22, 0.88)",
                                backdropFilter: "blur(14px)",
                                WebkitBackdropFilter: "blur(14px)",
                                border: "1px solid rgba(255, 255, 255, 0.14)",
                                boxShadow: "0 16px 42px rgba(0, 0, 0, 0.58)",
                                zIndex: 28,
                                pointerEvents: "none",
                            }}
                        />
                    )}
                    {state && (
                        <div
                            style={{
                                position: "absolute",
                                top: dynamicTop,
                                left: 0,
                                right: 0,
                                transform: "translateY(-50%)",
                                display: "flex",
                                justifyContent: "center",
                                alignItems: "center",
                                padding: "0 28px",
                                zIndex: 30,
                                pointerEvents: "none",
                            }}
                        >
                            <div
                                style={{
                                    display: "flex",
                                    flexDirection: "row",
                                    flexWrap: "nowrap",
                                    justifyContent: "center",
                                    alignItems: "center",
                                    gap: 16,
                                    maxWidth: "94%",
                                }}
                            >
                                {state.group.words.map((word, idx) => {
                                    const isActive = idx === state.activeWordIndex;
                                    const globalIdx = state.group.globalStartIndex + idx;
                                    const pillBg = getDynamicHighlightColor(globalIdx);
                                    const tiltDeg = getDynamicTiltDegrees(globalIdx);
                                    const wordSpring = spring({
                                        frame: Math.max(0, frame - word.startFrame),
                                        fps,
                                        config: { damping: 12, stiffness: 230, mass: 0.48 },
                                    });
                                    const wordScale = interpolate(
                                        wordSpring,
                                        [0, 1],
                                        [0.86, isActive ? 1.12 : 1.0]
                                    );

                                    return (
                                        <span
                                            key={`${word.startFrame}-${idx}`}
                                            style={{
                                                display: "inline-block",
                                                padding: isActive ? "8px 20px" : "6px 10px",
                                                borderRadius: 14,
                                                backgroundColor: isActive ? pillBg : "transparent",
                                                color: isActive ? "#000000" : "#FFFFFF",
                                                fontFamily: `${displayFont}, "Montserrat", "Poppins", "Bebas Neue", sans-serif`,
                                                fontSize: 64,
                                                fontWeight: 900,
                                                lineHeight: 1.15,
                                                letterSpacing: "-0.02em",
                                                textTransform: "uppercase",
                                                whiteSpace: "nowrap",
                                                transform: isActive
                                                    ? `scale(${wordScale}) rotate(${tiltDeg}deg)`
                                                    : `scale(${wordScale})`,
                                                boxShadow: isActive
                                                    ? "0 10px 26px rgba(0, 0, 0, 0.42)"
                                                    : "none",
                                                textShadow: isActive
                                                    ? "none"
                                                    : "0 4px 16px rgba(0,0,0,0.95), 0 0 4px #000",
                                            }}
                                        >
                                            {word.word.toUpperCase()}
                                        </span>
                                    );
                                })}
                            </div>
                        </div>
                    )}
                </>
            );
        }

        if (resolvedStyle === "pill") {
            const activeWord = getActivePillWord(captions, frame);
            if (!activeWord) return null;

            return (
                <div
                    style={{
                        position: "absolute",
                        top: resolvedTop,
                        left: 0,
                        right: 0,
                        transform: "translateY(-50%)",
                        display: "flex",
                        justifyContent: "center",
                        alignItems: "center",
                        padding: "0 36px",
                        zIndex: 30,
                        pointerEvents: "none",
                    }}
                >
                    <div
                        style={{
                            backgroundColor: "#FFFFFF",
                            color: "#000000",
                            padding: "10px 24px",
                            borderRadius: 14,
                            boxShadow: "0 10px 28px rgba(0, 0, 0, 0.36), 0 2px 6px rgba(0, 0, 0, 0.2)",
                            fontSize: 54,
                            fontWeight: 800,
                            lineHeight: 1.15,
                            letterSpacing: "-0.01em",
                            textTransform: "uppercase",
                            textAlign: "center",
                            maxWidth: "90%",
                        }}
                    >
                        {activeWord.word.toUpperCase()}
                    </div>
                </div>
            );
        }

        const currentIndex = lines.findIndex(
            (line) => frame >= line.startFrame && frame < line.endFrame
        );

        const activeLine = currentIndex >= 0 ? lines[currentIndex] : null;

        const positionStyle: React.CSSProperties =
            position === "top"
                ? { marginTop: 14, marginBottom: 14 }
                : position === "middle"
                    ? { marginTop: 10, marginBottom: 10 }
                    : { marginTop: 6, marginBottom: 8 };

        if (!activeLine) return null;

        const phraseProgress = spring({
            frame: Math.max(0, frame - activeLine.startFrame),
            fps,
            config: { damping: 13, stiffness: 180, mass: 0.65 },
        });

        const phraseScale = interpolate(phraseProgress, [0, 1], [0.88, 1]);
        const phraseOpacity = interpolate(phraseProgress, [0, 1], [0, 1]);

        return (
            <div
                style={{
                    width: "100%",
                    minHeight: 112,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    padding: "8px 12px",
                    ...positionStyle,
                }}
            >
                <div
                    style={{
                        display: "flex",
                        justifyContent: "center",
                        flexWrap: "wrap",
                        gap: "12px 24px",
                        maxWidth: "94%",
                        padding: "12px 22px",
                        borderRadius: 18,
                        backgroundColor: "rgba(4, 8, 20, 0.78)",
                        border: "1px solid rgba(148, 163, 184, 0.22)",
                        textAlign: "center",
                        transform: `scale(${phraseScale})`,
                        opacity: phraseOpacity,
                    }}
                >
                    {activeLine.words.map((word, index) => {
                        const isActive =
                            frame >= word.startFrame && frame < word.endFrame;

                        const isKeyword = [
                            ...globalKeywords,
                            ...(activeLine.keywords ?? []),
                        ].some((keyword) => normalize(keyword) === normalize(word.word));

                        const wordProgress = spring({
                            frame: Math.max(0, frame - word.startFrame),
                            fps,
                            config: { damping: 11, stiffness: 230, mass: 0.5 },
                        });

                        const wordScale = isActive
                            ? interpolate(wordProgress, [0, 1], [0.86, 1.08])
                            : 1;

                        return (
                            <span
                                key={`${word.startFrame}-${index}`}
                                style={{
                                    display: "inline-block",
                                    margin: "0 4px",
                                    fontSize: 54,
                                    fontWeight: 700,
                                    lineHeight: 1.2,
                                    letterSpacing: "-0.01em",
                                    textTransform: "uppercase",
                                    color: isActive
                                        ? highlightColor
                                        : isKeyword
                                            ? "#FDE68A"
                                            : "#FFFFFF",
                                    transform: `scale(${wordScale})`,
                                    textShadow:
                                        "0 3px 6px rgba(0,0,0,0.95), 0 0 14px rgba(0,0,0,0.75)",
                                    WebkitTextStroke: "1px rgba(0,0,0,0.4)",
                                    transformOrigin: "center bottom",
                                }}
                            >
                                {word.word}
                            </span>
                        );
                    })}
                </div>
            </div>
        );
    };
