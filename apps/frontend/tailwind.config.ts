import type { Config } from "tailwindcss";
const sharedConfig = require("../../tailwind.config.js");

const config: Config = {
  ...sharedConfig,
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "../../packages/ui/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  presets: [require("@monorepo/config/tailwind-preset")],
};

export default config;