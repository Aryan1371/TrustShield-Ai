/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        darkBg: "#0a0e1a",
        cardBg: "#0d1635",
        navyBorder: "#1e293b",
        cyberBlue: "#3b82f6",
        cyberCyan: "#06b6d4",
        riskLow: "#10b981",
        riskMedium: "#f59e0b",
        riskHigh: "#f43f5e",
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'monospace'],
      }
    },
  },
  plugins: [],
}

