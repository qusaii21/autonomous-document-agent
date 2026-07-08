/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["'IBM Plex Mono'", "ui-monospace", "monospace"],
      },
      colors: {
        canvas: {
          DEFAULT: "#FBFBFA",
          dark: "#0E0F11",
        },
        surface: {
          DEFAULT: "#FFFFFF",
          dark: "#17181B",
        },
        border: {
          DEFAULT: "#E7E6E3",
          dark: "#2A2C30",
        },
        ink: {
          DEFAULT: "#17181B",
          dark: "#F2F1EE",
        },
        muted: {
          DEFAULT: "#6B6D76",
          dark: "#9A9CA5",
        },
        accent: {
          DEFAULT: "#5B4FE9",
          soft: "#EEEDFD",
          softDark: "#221F3D",
        },
        status: {
          pending: "#9A9CA5",
          running: "#D97E1B",
          completed: "#1F9D55",
          failed: "#E5484D",
          inserted: "#2F80ED",
        },
      },
      borderRadius: {
        md: "8px",
        lg: "12px",
        xl: "16px",
      },
      boxShadow: {
        subtle: "0 1px 2px rgba(23, 24, 27, 0.04), 0 1px 8px rgba(23, 24, 27, 0.04)",
      },
      keyframes: {
        pulseRing: {
          "0%": { boxShadow: "0 0 0 0 rgba(91, 79, 233, 0.35)" },
          "100%": { boxShadow: "0 0 0 10px rgba(91, 79, 233, 0)" },
        },
      },
      animation: {
        pulseRing: "pulseRing 1.6s cubic-bezier(0.4, 0, 0.6, 1) infinite",
      },
    },
  },
  plugins: [],
};
