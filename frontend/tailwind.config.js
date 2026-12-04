/** @type {import('tailwindcss').Config} */
const rgb = (channel) => `rgb(var(${channel}) / <alpha-value>)`

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        background: rgb("--background"),
        foreground: rgb("--foreground"),
        card: rgb("--card"),
        border: rgb("--border"),
        muted: {
          DEFAULT: rgb("--muted"),
          foreground: rgb("--muted-foreground"),
        },
        primary: {
          DEFAULT: rgb("--primary"),
          hover: rgb("--primary-hover"),
          foreground: rgb("--primary-foreground"),
        },
        brand: {
          panel: rgb("--brand-panel"),
          nav: rgb("--brand-nav"),
          "nav-active": rgb("--brand-nav-active"),
          "nav-text": rgb("--brand-nav-text"),
          focus: rgb("--brand-focus"),
        },
        success: {
          DEFAULT: rgb("--success"),
          soft: rgb("--success-soft"),
        },
        warn: {
          DEFAULT: rgb("--warn"),
          soft: rgb("--warn-soft"),
        },
        danger: {
          DEFAULT: rgb("--danger"),
          soft: rgb("--danger-soft"),
        },
      },
    },
  },
  plugins: [],
}
