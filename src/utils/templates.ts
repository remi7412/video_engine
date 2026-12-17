import { TemplateId } from "../types";

export type TemplateTheme = {
    id: TemplateId;
    label: string;
    backgroundColor: string;
    badgeBg: string;
    badgeBorder: string;
    badgeText: string;
    progressGradient: string;
    accentColor: string;
};

const TEMPLATE_THEMES: Record<TemplateId, TemplateTheme> = {
    code_tutorial: {
        id: "code_tutorial",
        label: "Code Tutorial",
        backgroundColor: "#050816",
        badgeBg: "rgba(234, 179, 8, 0.14)",
        badgeBorder: "rgba(234, 179, 8, 0.45)",
        badgeText: "#FACC15",
        progressGradient: "linear-gradient(90deg, #EAB308, #10B981, #3B82F6, #EF4444)",
        accentColor: "#FACC15",
    },
    workflow_demo: {
        id: "workflow_demo",
        label: "Workflow Demo",
        backgroundColor: "#040A18",
        badgeBg: "rgba(16, 185, 129, 0.16)",
        badgeBorder: "rgba(16, 185, 129, 0.5)",
        badgeText: "#34D399",
        progressGradient: "linear-gradient(90deg, #10B981, #22D3EE, #3B82F6)",
        accentColor: "#10B981",
    },
    ai_explainer: {
        id: "ai_explainer",
        label: "AI Explainer",
        backgroundColor: "#06091B",
        badgeBg: "rgba(59, 130, 246, 0.18)",
        badgeBorder: "rgba(59, 130, 246, 0.55)",
        badgeText: "#60A5FA",
        progressGradient: "linear-gradient(90deg, #3B82F6, #8B5CF6, #22D3EE)",
        accentColor: "#3B82F6",
    },
};

export function getTemplateTheme(template?: TemplateId): TemplateTheme {
    if (template && TEMPLATE_THEMES[template]) {
        return TEMPLATE_THEMES[template];
    }
    return TEMPLATE_THEMES.code_tutorial;
}
