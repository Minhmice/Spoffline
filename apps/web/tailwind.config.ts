import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: "#0e0e0e",
        surface: "#131313",
        "surface-container-lowest": "#0e0e0e",
        "surface-container-low": "#171717",
        "surface-container": "#201f1f",
        "surface-container-high": "#2a2a2a",
        "surface-bright": "#393939",
        "surface-glass": "rgba(19, 19, 19, 0.72)",
        primary: "#53e076",
        "primary-dim": "#1db954",
        "on-primary": "#003915",
        "on-surface": "#e5e2e1",
        "on-surface-variant": "#acabaa",
        outline: "#767575",
        "outline-variant": "rgba(118, 117, 117, 0.15)",
        border: "rgba(118, 117, 117, 0.15)",
        error: "#f87171",
        success: "#53e076",
        "log-text": "#99d59d",
      },
      fontFamily: {
        sans: ["var(--font-body)", "system-ui", "sans-serif"],
        headline: ["var(--font-headline)", "system-ui", "sans-serif"],
      },
      borderRadius: {
        xl: "0.75rem",
        "2xl": "1rem",
        full: "9999px",
      },
      boxShadow: {
        card: "0 20px 50px rgba(0, 0, 0, 0.28)",
        floating: "0 24px 64px rgba(0, 0, 0, 0.42)",
        "album-glow": "0 20px 60px rgba(29, 185, 84, 0.22)",
        "primary-soft": "0 12px 36px rgba(29, 185, 84, 0.26)",
      },
      keyframes: {
        shimmer: {
          "0%": { transform: "translateX(-100%)" },
          "100%": { transform: "translateX(100%)" },
        },
      },
      animation: {
        shimmer: "shimmer 2.4s linear infinite",
      },
    },
  },
  plugins: [],
};

export default config;
