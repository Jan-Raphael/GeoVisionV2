/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        // Token palette referenced by CLAUDE.md. Placeholder values — refine
        // when the visual design lands.
        blueprint: {
          50: "#eef4ff",
          500: "#3b6ef5",
          700: "#2749a8",
          900: "#16264f",
        },
        signal: {
          500: "#f59e0b",
          700: "#b45309",
        },
        concrete: {
          50: "#f7f7f6",
          200: "#e3e3e0",
          500: "#8a8a85",
          800: "#3a3a37",
        },
      },
      fontFamily: {
        display: ["Inter", "system-ui", "sans-serif"],
        mono: ["ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
      },
    },
  },
  plugins: [],
};
