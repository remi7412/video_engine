import React from "react";
import * as simpleIcons from "simple-icons";
import type { SimpleIcon } from "simple-icons";
import AwsIcon from "@thesvg/react/aws";
import OpenaiIcon from "@thesvg/react/openai";

export type ResolvedBrandIcon =
    | { kind: "path"; title: string; hex: string; path: string }
    | {
          kind: "component";
          title: string;
          hex: string;
          render: (size: number) => React.ReactNode;
      };

const CUSTOM_BRAND_ICONS: Record<string, ResolvedBrandIcon> = {
    aws: {
        kind: "component",
        title: "AWS",
        hex: "#FF9900",
        render: (size) => <AwsIcon width={size} height={size} color="#F8FAFC" />,
    },
    amazonaws: {
        kind: "component",
        title: "AWS",
        hex: "#FF9900",
        render: (size) => <AwsIcon width={size} height={size} color="#F8FAFC" />,
    },
    openai: {
        kind: "component",
        title: "OpenAI",
        hex: "#10A37F",
        render: (size) => <OpenaiIcon width={size} height={size} variant="dark" />,
    },
    chatgpt: {
        kind: "component",
        title: "OpenAI",
        hex: "#10A37F",
        render: (size) => <OpenaiIcon width={size} height={size} variant="dark" />,
    },
    microsoft: {
        kind: "component",
        title: "Microsoft",
        hex: "#00A4EF",
        render: (size) => (
            <svg width={size} height={size} viewBox="0 0 24 24">
                <rect x="2" y="2" width="9" height="9" fill="#F25022" />
                <rect x="13" y="2" width="9" height="9" fill="#7FBA00" />
                <rect x="2" y="13" width="9" height="9" fill="#00A4EF" />
                <rect x="13" y="13" width="9" height="9" fill="#FFB900" />
            </svg>
        ),
    },
    windows: {
        kind: "component",
        title: "Windows",
        hex: "#00ADEF",
        render: (size) => (
            <svg width={size} height={size} viewBox="0 0 24 24" fill="#00ADEF">
                <path d="M2 3.5L11 2.2V11.2H2V3.5ZM12.5 2L22 0.7V11.2H12.5V2ZM2 12.6H11V21.7L2 20.4V12.6ZM12.5 12.6H22V23.3L12.5 21.9V12.6Z" />
            </svg>
        ),
    },
};

export function getBrandIcon(slug: string): ResolvedBrandIcon | null {
    const clean = slug.toLowerCase().replace(/[^a-z0-9]/g, "");
    if (CUSTOM_BRAND_ICONS[clean]) {
        return CUSTOM_BRAND_ICONS[clean];
    }

    const aliases: Record<string, string> = {
        gemini: "googlegemini",
        gcp: "googlecloud",
        bash: "gnubash",
        shell: "gnubash",
        n8n: "n8n",
        github: "github",
        google: "google",
        python: "python",
        docker: "docker",
        linux: "linux",
        vercel: "vercel",
        supabase: "supabase",
    };
    const resolved = aliases[clean] || clean;
    const key = "si" + resolved.charAt(0).toUpperCase() + resolved.slice(1);
    const iconsMap = simpleIcons as unknown as Record<string, SimpleIcon | undefined>;
    const icon = iconsMap[key];
    if (!icon || !icon.path) return null;
    const hex = icon.hex === "181717" || icon.hex === "000000" ? "F8FAFC" : icon.hex;
    return { kind: "path", title: icon.title, hex: `#${hex}`, path: icon.path };
}

export const BrandIconGlyph: React.FC<{ icon: ResolvedBrandIcon; size: number }> = ({
    icon,
    size,
}) => {
    if (icon.kind === "component") {
        return <>{icon.render(size)}</>;
    }
    return (
        <svg width={size} height={size} viewBox="0 0 24 24" fill={icon.hex}>
            <path d={icon.path} />
        </svg>
    );
};

export const BrandBadge: React.FC<{ slug: string; size?: number }> = ({
    slug,
    size = 26,
}) => {
    const icon = getBrandIcon(slug);
    if (!icon) {
        return (
            <span
                style={{
                    padding: "6px 14px",
                    borderRadius: 10,
                    backgroundColor: "#1E293B",
                    color: "#E2E8F0",
                    fontSize: 20,
                    fontWeight: 700,
                    textTransform: "uppercase",
                }}
            >
                {slug}
            </span>
        );
    }
    return (
        <div
            style={{
                display: "flex",
                alignItems: "center",
                gap: 10,
                padding: "8px 16px",
                borderRadius: 12,
                backgroundColor: "rgba(15, 23, 42, 0.9)",
                border: `1px solid ${icon.hex}55`,
                boxShadow: `0 4px 16px ${icon.hex}22`,
            }}
        >
            <BrandIconGlyph icon={icon} size={size} />
            <span style={{ color: "#F8FAFC", fontSize: 22, fontWeight: 700 }}>
                {icon.title}
            </span>
        </div>
    );
};
