export type CaptionWord = {
    word: string;
    startFrame: number;
    endFrame: number;
};

export type SentenceCaption = {
    text: string;
    startFrame: number;
    endFrame: number;
    keywords?: string[];
};

export type StyleMode = "default" | "reelShowcase";

export type CaptionStyle = "stacked" | "pill" | "dynamic-row";

export type CaptionPositionMode = "fixed" | "dynamic";

export type SlideMotion = "none" | "zoom-in" | "zoom-out" | "punch";

export type SfxEvent = {
    atSecond: number;
    file: string;
    volume?: number;
};

export type CaptionConfig = {
    mode?: "word" | "sentence";
    style?: CaptionStyle;
    position?: "bottom" | "middle" | "top";
    emphasisKeywords?: string[];
    highlightColor?: string;
};

export type WorkflowNode = {
    title: string;
    subtitle: string;
    logo?: string; // e.g., "n8n", "github", "aws", "openai", "google", "python", "docker"
    switchOn?: boolean;
};

export type CodeSlide = {
    startFrame: number;
    endFrame: number;
    mode?: "code" | "workflow" | "showcase"; // defaults to "code" if omitted
    badge: string;
    logos?: string[]; // Brand badges displayed above the card
    title?: string;
    subtitle?: string;
    bgGradient?: string;
    mediaSrc?: string;
    motion?: SlideMotion;
    durationSeconds?: number;
    // Used when mode === "code"
    codeTitle?: string;
    codeSnippet?: string;
    // Used when mode === "workflow"
    nodes?: WorkflowNode[];
};

export type TemplateId =
    | "workflow_demo"
    | "ai_explainer"
    | "code_tutorial";

export type SceneType =
    | "screen_recording"
    | "ai_image"
    | "image"
    | "code"
    | "diagram"
    | "text"
    | "video";

export type TransitionType =
    | "fade"
    | "cut"
    | "slide"
    | "zoom"
    | "crossfade";

export type SceneTransition = {
    type?: TransitionType;
    durationFrames?: number;
};

export type ScreenHighlightBox = {
    x: number; // percentage 0..100 from left
    y: number; // percentage 0..100 from top
    width: number; // percentage 0..100
    height: number; // percentage 0..100
    label?: string;
    color?: string;
};

export type AnimatedCursorConfig = {
    fromX: number; // percentage 0..100
    fromY: number; // percentage 0..100
    toX: number; // percentage 0..100
    toY: number; // percentage 0..100
    clickFrameOffset?: number; // local frame inside scene to trigger click pulse
};

export type SceneEffects = {
    fitMode?: "cover" | "contain" | "fill" | "reframe";
    panX?: number; // -1 to 1
    panY?: number; // -1 to 1
    zoomStart?: number;
    zoomEnd?: number;
    kenBurns?: boolean;
    highlightBox?: ScreenHighlightBox;
    cursor?: AnimatedCursorConfig;
    overlayText?: string;
    overlaySubtext?: string;
};

export type DurationMode =
    | "quick"
    | "standard"
    | "extended"
    | "deep_dive"
    | "custom";

export type DurationConfig = {
    mode: DurationMode;
    targetDurationSeconds: number;
    minimumDurationSeconds: number;
    maximumDurationSeconds: number;
};

export type StoryRole =
    | "hook"
    | "problem"
    | "context"
    | "demonstration"
    | "explanation"
    | "result"
    | "cta";

export type ExplainerPresetId =
    | "parallel_hook"
    | "branch_split"
    | "orca_workspace"
    | "git_worktrees"
    | "diff_review"
    | "human_review_outro"
    | "freehand_problem_overload"
    | "freehand_single_tool_hook"
    | "freehand_three_components"
    | "freehand_self_managed_loop"
    | "freehand_benchmark_qualified"
    | "freehand_limitations_security"
    | "freehand_lesson_cta"
    | "dify_mcp_hook"
    | "dify_mcp_problem"
    | "dify_mcp_bridge"
    | "dify_mcp_execution"
    | "dify_mcp_files"
    | "dify_mcp_async_jobs"
    | "dify_mcp_guardrails"
    | "dify_mcp_outro";

export type ExplainerCardItem = {
    id: string;
    label: string;
    title: string;
    subtitle?: string;
    branch?: string;
    codeSnippet?: string;
    statusText?: string;
    accentColor?: string;
    logo?: string;
    selected?: boolean;
    diffSummary?: string;
};

export type ExplainerSceneConfig = {
    preset: ExplainerPresetId;
    kicker?: string;
    headline?: string;
    subline?: string;
    promptText?: string;
    illustrationNotice?: string;
    warningText?: string;
    ctaText?: string;
    keywords?: string[];
    cards?: ExplainerCardItem[];
};

export type SceneItem = {
    id: string;
    type: SceneType;
    role?: StoryRole;
    startFrame: number;
    endFrame: number;
    badge?: string;
    title?: string;
    subtitle?: string;
    logos?: string[];
    src?: string;
    sourceAsset?: string;
    illustrative?: boolean;
    assetLabel?: string;
    missingAsset?: boolean;
    trimStartSeconds?: number;
    trimEndSeconds?: number;
    muteSourceAudio?: boolean;
    sourceAudioVolume?: number;
    transition?: SceneTransition;
    caption?: string;
    narrationSegment?: string;
    effects?: SceneEffects;
    explainer?: ExplainerSceneConfig;
    // Code scene fields
    codeTitle?: string;
    codeSnippet?: string;
    // Diagram scene fields
    nodes?: WorkflowNode[];
    // Text scene fields
    bulletPoints?: string[];
};

export type AudioConfig = {
    voiceVolume?: number;
    voiceFadeInSeconds?: number;
    voiceFadeOutSeconds?: number;
    bgMusicVolume?: number;
    bgMusicFadeInSeconds?: number;
    bgMusicFadeOutSeconds?: number;
    enableSfx?: boolean;
};

export type TechShortProps = {
    hookTitle: string;
    channelName?: string;
    channelHandle: string;
    channelTagline?: string;
    template?: TemplateId;
    styleMode?: StyleMode;
    captionStyle?: CaptionStyle;
    captionPositionMode?: CaptionPositionMode;
    captionY?: string | number;
    captionBackdrop?: boolean;
    duration?: DurationConfig;
    actualDurationSeconds?: number;
    audioFileName: string;
    baseVideo?: string | null;
    baseVideoScale?: number;
    baseVideoOffsetY?: number;
    keepBaseAudio?: boolean;
    bgMusic?: string | null;
    bgMusicFileName?: string | null;
    enableBgMusic?: boolean;
    bgMusicVolume?: number;
    audioConfig?: AudioConfig;
    sfxEvents?: SfxEvent[];
    captionConfig?: CaptionConfig;
    slides: CodeSlide[];
    scenes?: SceneItem[];
    captions: CaptionWord[];
    sentenceCaptions?: SentenceCaption[];
};
