import React from "react";
import { Composition, CalculateMetadataFunction } from "remotion";
import { TechShort } from "./TechShort";
import { AIOpsLongForm, AIOpsLongFormProps } from "./AIOpsLongForm";
import { AIOpsPromoReel } from "./AIOpsPromoReel";
import {
  InstagramReel,
  INSTAGRAM_REEL_DURATION,
} from "./components/InstagramReel";
import { TechShortProps } from "./types";

const sampleProps: TechShortProps = {
  hookTitle: "Stop Hardcoding API Keys in n8n Workflows",
  channelName: "Taskeen AIOps",
  channelHandle: "@taskeen_aiops",
  channelTagline: "BUILD AI SYSTEMS THAT WORK",
  audioFileName: "",
  bgMusicFileName: "bg_music.mp3",
  enableBgMusic: true,
  bgMusicVolume: 0.08,
  slides: [
    {
      startFrame: 0,
      endFrame: 150,
      badge: "Step 1 • Security",
      codeTitle: "bad_practice.json",
      codeSnippet: `{\n  "headers": {\n    "Authorization": "Bearer sk-live-98a7f..."\n  }\n}`,
    },
  ],
  captions: [
    { word: "Never", startFrame: 0, endFrame: 30 },
    { word: "leak", startFrame: 31, endFrame: 60 },
    { word: "API", startFrame: 61, endFrame: 90 },
    { word: "keys.", startFrame: 91, endFrame: 150 },
  ],
};

const calculateMetadata: CalculateMetadataFunction<TechShortProps> = ({ props }) => {
  let durationInFrames = 900;
  if (props.scenes && props.scenes.length > 0) {
    const lastScene = props.scenes[props.scenes.length - 1];
    durationInFrames = Math.max(1, lastScene.endFrame + 1);
  } else {
    const lastSlide = props.slides[props.slides.length - 1];
    durationInFrames = lastSlide ? Math.max(1, lastSlide.endFrame + 1) : 900;
  }
  return {
    durationInFrames,
    fps: 30,
    width: 1080,
    height: 1920,
  };
};

const calculateLongFormMetadata: CalculateMetadataFunction<AIOpsLongFormProps> = ({ props }) => {
  const lastScene = props.scenes[props.scenes.length - 1];
  const durationInFrames = lastScene ? Math.max(1, lastScene.endFrame + 1) : 18750;
  return {
    durationInFrames,
    fps: 30,
    width: 1920,
    height: 1080,
  };
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="TechShort"
        component={TechShort}
        durationInFrames={900}
        fps={30}
        width={1080}
        height={1920}
        calculateMetadata={calculateMetadata}
        defaultProps={sampleProps}
      />
      <Composition
        id="InstagramReel"
        component={InstagramReel}
        durationInFrames={INSTAGRAM_REEL_DURATION}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="AIOpsLongForm"
        component={AIOpsLongForm}
        durationInFrames={18750}
        fps={30}
        width={1920}
        height={1080}
        calculateMetadata={calculateLongFormMetadata}
        defaultProps={{
          title: "I Built an AI Agent That Investigates Server Errors Automatically",
          scenes: [
            { id: "scene_01", title: "Hook", startFrame: 0, endFrame: 1049 },
            { id: "scene_02", title: "Architecture", startFrame: 1050, endFrame: 3449 },
            { id: "scene_03", title: "Log Parsing", startFrame: 3450, endFrame: 7649 },
            { id: "scene_04", title: "Grouping", startFrame: 7650, endFrame: 11549 },
            { id: "scene_05", title: "Terminal Demo", startFrame: 11550, endFrame: 15149 },
            { id: "scene_06", title: "Regression Tests", startFrame: 15150, endFrame: 17249 },
            { id: "scene_07", title: "Limitations", startFrame: 17250, endFrame: 18749 },
          ],
          captions: [],
        }}
      />
      <Composition
        id="AIOpsPromoReel"
        component={AIOpsPromoReel}
        durationInFrames={1260}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ captions: [] }}
      />
    </>
  );
};
