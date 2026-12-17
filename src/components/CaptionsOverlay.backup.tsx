import React from "react";
import { interpolate, spring } from "remotion";
import { CaptionConfig, CaptionWord, SentenceCaption } from "../types";

export type CaptionLine = {
    words: CaptionWord[];
    startFrame: number;
    endFrame: number;
    colorIndex: number;
    keywords?: string[];
};

const MAX_WORDS_PER_PHRASE = 3;
const MAX_PHRASE_CHARS = 24;
const SENTENCE_PAUSE_GAP_FRAMES = 12;

export function buildCaptionLines(captions: CaptionWord[]): CaptionLine[] {
    const lines: CaptionLine[] = [];
    let currentWords: CaptionWord[] = [];
    let currentChars = 0;

    const flush = () => {
        if (currentWords.length === 0) return;

        lines.push({
            words: currentWords,
            startFrame: currentWords[0].startFrame,
            endFrame: currentWords[currentWords.length - 1].endFrame,
            colorIndex: lines.length,
        });

        currentWords = [];
        currentChars = 0;
    };

    for (const word of captions) {
        const wordText = word.word.trim();
        if (!wordText) continue;

        if (currentWords.length > 0) {
            const previousWord = currentWords[currentWords.length - 1];
            const gap = word.startFrame - previousWord.endFrame;
            const projectedChars = currentChars + 1 + wordText.length;

            if (
                currentWords.length >= MAX_WORDS_PER_PHRASE ||
                gap > SENTENCE_PAUSE_GAP_FRAMES ||
                projectedChars > MAX_PHRASE_CHARS ||
                wordText.length >= 16 ||
                previousWord.word.trim().length >= 16
            ) {
                flush();
            }
        }

        currentWords.push(word);
        currentChars +=
            (currentWords.length > 1 ? 1 : 0) + wordText.length;
    }

    flush();
    return lines;
}

function buildSentenceCaptionLines(
    sentenceCaptions: SentenceCaption[]
): CaptionLine[] {
    const lines: CaptionLine[] = [];

    sentenceCaptions.forEach((item) => {
        const tokens = item.text.trim().split(/\s+/).filter(Boolean);
        if (tokens.length === 0) return;

        const span = Math.max(1, item.endFrame - item.startFrame);
        const perWord = span / tokens.length;

        const words: CaptionWord[] = tokens.map((token, index) => ({
            word: token,
            startFrame: Math.round(item.startFrame + index * perWord),
            endFrame: Math.round(item.startFrame + (index + 1) * perWord),
        }));

        for (let i = 0; i < words.length; i += MAX_WORDS_PER_PHRASE) {
            const phraseWords = words.slice(
                i,
                i + MAX_WORDS_PER_PHRASE
            );

            lines.push({
                words: phraseWords,
                startFrame: phraseWords[0].startFrame,
                endFrame: phraseWords[phraseWords.length - 1].endFrame,
                colorIndex: lines.length,
                keywords: item.keywords,
            });
        }
    });

    return lines;
}

export function resolveCurrentLineIndex(
    allLines: CaptionLine[],
    frame: number
): number {
    if (allLines.length === 0) return 0;

    const exactIndex = allLines.findIndex(
        (line) => frame >= line.startFrame && frame <= line.endFrame
    );

    if (exactIndex !== -1) return exactIndex;

    let lastStartedIndex = 0;

    for (let i = 0; i < allLines.length; i++) {
        if (frame >= allLines[i].startFrame) {
            lastStartedIndex = i;
        } else {
            break;
        }
    }

    return lastStartedIndex;
}

export const CaptionsOverlay: React.FC<{
    captions: CaptionWord[];
    sentenceCaptions?: SentenceCaption[];
    captionConfig?: CaptionConfig;
    frame: number;
    fps: number;
}> = ({ captions, sentenceCaptions, captionConfig, frame, fps }) => {
    const mode = captionConfig?.mode ?? "word";
    const position = captionConfig?.position ?? "bottom";

    const allLines = React.useMemo(() => {
        if (
            mode === "sentence" &&
            sentenceCaptions &&
            sentenceCaptions.length > 0
        ) {
            return buildSentenceCaptionLines(sentenceCaptions);
        }

        return buildCaptionLines(captions);
    }, [mode, sentenceCaptions, captions]);

    if (allLines.length === 0 || frame < allLines[0].startFrame) {
        return null;
    }

    const currentLineIndex = resolveCurrentLineIndex(allLines, frame);
    const currentLine = allLines[currentLineIndex];

    if (!currentLine) return null;

    const exactWordIndex = currentLine.words.findIndex(
        (word) => frame >= word.startFrame && frame < word.endFrame
    );

    let activeWordIndex = exactWordIndex;

    if (activeWordIndex === -1) {
        for (let i = 0; i < currentLine.words.length; i++) {
            if (frame >= currentLine.words[i].startFrame) {
                activeWordIndex = i;
            } else {
                break;
            }
        }
    }

    const positionStyle: React.CSSProperties =
        position === "top"
            ? { marginTop: 14, marginBottom: 14 }
            : position === "middle"
              ? { marginTop: 10, marginBottom: 10 }
              : { marginTop: 6, marginBottom: 8 };

    return (
        <div
            style={{
                width: "100%",
                minHeight: 112,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                padding: "12px 16px",
                boxSizing: "border-box",
                ...positionStyle,
            }}
        >
            <div
                style={{
                    display: "flex",
                    flexWrap: "wrap",
                    justifyContent: "center",
                    alignItems: "center",
                    columnGap: 12,
                    rowGap: 4,
                    maxWidth: "100%",
                    padding: "12px 20px",
                    borderRadius: 18,
                    backgroundColor: "rgba(0, 0, 0, 0.48)",
                    textAlign: "center",
                }}
            >
                {currentLine.words.map((word, index) => {
                    const isActive = index === activeWordIndex;
                    const hasStarted = frame >= word.startFrame;

                    const wordSpring = spring({
                        frame: Math.max(0, frame - word.startFrame),
                        fps,
                        config: {
                            damping: 12,
                            stiffness: 190,
                            mass: 0.65,
                        },
                    });

                    const scale = isActive
                        ? interpolate(wordSpring, [0, 1], [0.78, 1])
                        : 1;

                    const translateY = isActive
                        ? interpolate(wordSpring, [0, 1], [10, 0])
                        : 0;

                    return (
                        <span
                            key={`${word.startFrame}-${index}-${word.word}`}
                            style={{
                                display: "inline-block",
                                fontSize: mode === "sentence" ? 42 : 48,
                                lineHeight: 1.18,
                                fontWeight: 900,
                                letterSpacing: "-0.035em",
                                textTransform: "uppercase",
                                whiteSpace: "pre",
                                color: isActive ? "#FACC15" : "#FFFFFF",
                                opacity: hasStarted ? 1 : 0.72,
                                transform: `translateY(${translateY}px) scale(${scale})`,
                                transformOrigin: "center bottom",
                                WebkitTextStroke: "1.2px rgba(0,0,0,0.85)",
                                textShadow:
                                    "0 3px 5px rgba(0,0,0,0.95), 0 0 14px rgba(0,0,0,0.65)",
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
