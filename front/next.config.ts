import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Servidor autónomo (.next/standalone): la imagen no necesita node_modules ni npm.
  output: "standalone",
};

export default nextConfig;
