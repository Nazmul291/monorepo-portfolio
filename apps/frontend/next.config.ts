import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  transpilePackages: ["@monorepo/ui", "@monorepo/utils"],
};

export default nextConfig;