import { loadFont as loadHeadingFont } from "@remotion/google-fonts/SpaceGrotesk";
import { loadFont as loadMonoFont } from "@remotion/google-fonts/JetBrainsMono";
import { loadFont as loadDisplayFont } from "@remotion/google-fonts/Montserrat";

// Preserves Milestone 1 optimized loading: exact weights & latin subset, 1 request each.
export const { fontFamily: headingFont } = loadHeadingFont("normal", {
    weights: ["700"],
    subsets: ["latin"],
});

export const { fontFamily: monoFont } = loadMonoFont("normal", {
    weights: ["400"],
    subsets: ["latin"],
});

export const { fontFamily: displayFont } = loadDisplayFont("normal", {
    weights: ["900"],
    subsets: ["latin"],
});
