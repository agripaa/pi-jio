import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  // We share a machine with other lockfiles; pin the workspace root to this app.
  outputFileTracingRoot: __dirname,
};

export default nextConfig;
