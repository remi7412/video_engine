import React from "react";
import { Audio, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { whoosh } from "@remotion/sfx";
import { SceneItem } from "../types";
import { TemplateTheme } from "../utils/templates";
import { CodeTerminal } from "./CodeTerminal";
import { ScreenRecordingScene } from "./ScreenRecordingScene";
import { TextScene } from "./TextScene";
import { VisualImageScene } from "./VisualImageScene";
import { WorkflowCanvas } from "./WorkflowCanvas";
import { ParallelAgentsExplainerScene } from "./explainer/ParallelAgentsExplainerScene";

const DEFAULT_TRANSITION_FRAMES = 10;

const SceneWrapper: React.FC<{
    scene: SceneItem;
    durationFrames: number;
    theme: TemplateTheme;
    fps: number;
}> = ({ scene, durationFrames, theme, fps }) => {
    const localFrame = useCurrentFrame();
    const transitionType = scene.transition?.type ?? "fade";
    const tFrames =
        transitionType === "cut"
            ? 0
            : Math.min(
                Math.max(1, scene.transition?.durationFrames ?? DEFAULT_TRANSITION_FRAMES),
                Math.max(1, Math.floor(durationFrames / 2))
            );

    const enterSpring = spring({
        frame: localFrame,
        fps,
        config: { damping: 16, stiffness: 135 },
    });

    let opacity = 1;
    let transform = "none";

    if (transitionType === "fade" || transitionType === "crossfade") {
        const fadeIn =
            tFrames > 0
                ? interpolate(localFrame, [0, tFrames], [transitionType === "crossfade" ? 0.15 : 0.25, 1], {
                    extrapolateLeft: "clamp",
                    extrapolateRight: "clamp",
                })
                : 1;
        opacity = fadeIn;
        transform = `translateY(${interpolate(enterSpring, [0, 1], [12, 0])}px)`;
    } else if (transitionType === "slide") {
        opacity = enterSpring;
        transform = `translateX(${interpolate(enterSpring, [0, 1], [48, 0])}px)`;
    } else if (transitionType === "zoom") {
        opacity = enterSpring;
        transform = `scale(${interpolate(enterSpring, [0, 1], [0.92, 1])})`;
    }

    const renderBody = () => {
        if (scene.explainer) {
            return (
                <ParallelAgentsExplainerScene
                    config={scene.explainer}
                    sceneFrame={localFrame}
                    durationFrames={durationFrames}
                    fps={fps}
                    accentColor={theme.accentColor}
                />
            );
        }

        switch (scene.type) {
            case "screen_recording":
            case "video":
                return (
                    <ScreenRecordingScene
                        src={scene.src}
                        missingAsset={scene.missingAsset}
                        illustrative={scene.illustrative}
                        assetLabel={scene.assetLabel}
                        title={scene.title}
                        trimStartSeconds={scene.trimStartSeconds}
                        trimEndSeconds={scene.trimEndSeconds}
                        muteSourceAudio={scene.muteSourceAudio}
                        sourceAudioVolume={scene.sourceAudioVolume}
                        effects={scene.effects}
                        sceneFrame={localFrame}
                        durationFrames={durationFrames}
                        fps={fps}
                        accentColor={theme.accentColor}
                        label={
                            scene.type === "video"
                                ? "Video Clip"
                                : "Screen Recording"
                        }
                    />
                );
            case "ai_image":
            case "image":
                return (
                    <VisualImageScene
                        src={scene.src}
                        missingAsset={scene.missingAsset}
                        illustrative={scene.illustrative}
                        assetLabel={scene.assetLabel}
                        title={scene.title}
                        effects={scene.effects}
                        sceneFrame={localFrame}
                        durationFrames={durationFrames}
                        fps={fps}
                        accentColor={theme.accentColor}
                        label={scene.type === "ai_image" ? "AI Visual" : "Image"}
                    />
                );
            case "diagram":
                return (
                    <WorkflowCanvas
                        nodes={scene.nodes ?? []}
                        slideFrame={localFrame}
                        fps={fps}
                    />
                );
            case "text":
                return (
                    <TextScene
                        title={scene.title}
                        subtitle={scene.subtitle}
                        bulletPoints={scene.bulletPoints}
                        sceneFrame={localFrame}
                        fps={fps}
                        accentColor={theme.accentColor}
                    />
                );
            case "code":
            default:
                return (
                    <CodeTerminal
                        codeTitle={scene.codeTitle || scene.title}
                        codeSnippet={scene.codeSnippet}
                    />
                );
        }
    };

    return (
        <div
            style={{
                width: "100%",
                opacity,
                transform,
            }}
        >
            {renderBody()}
        </div>
    );
};

export const SceneTimeline: React.FC<{
    scenes: SceneItem[];
    theme: TemplateTheme;
    enableSfx?: boolean;
}> = ({ scenes, theme, enableSfx = true }) => {
    const { fps } = useVideoConfig();

    return (
        <div style={{ position: "relative", width: "100%" }}>
            {scenes.map((scene, idx) => {
                const duration = Math.max(1, scene.endFrame - scene.startFrame + 1);
                const playSfx =
                    enableSfx &&
                    idx > 0 &&
                    scene.startFrame > 0 &&
                    scene.transition?.type !== "cut";
                return (
                    <Sequence
                        key={`${scene.id}-${idx}`}
                        from={scene.startFrame}
                        durationInFrames={duration}
                        layout="none"
                    >
                        {playSfx && (
                            <Sequence durationInFrames={Math.min(25, duration)} layout="none">
                                <Audio src={whoosh} volume={0.25} />
                            </Sequence>
                        )}
                        <SceneWrapper
                            scene={scene}
                            durationFrames={duration}
                            theme={theme}
                            fps={fps}
                        />
                    </Sequence>
                );
            })}
        </div>
    );
};
