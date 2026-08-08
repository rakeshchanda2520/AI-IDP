import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#17202a",
        panel: "#f7f8fa",
        line: "#d8dee6",
        brand: "#0f766e",
        accent: "#2563eb",
        warn: "#b45309"
      }
    }
  },
  plugins: []
};

export default config;

