import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // the 2023 GS27 site lives in public/2023 as plain files; the course study sites live in public/study/<code>
  // (scripts/import_study_sites.py). Both use relative asset paths, so they must open at .../index.html.
  async redirects() {
    return [
      { source: "/2023", destination: "/2023/index.html", permanent: false },
      { source: "/study/:code", destination: "/study/:code/index.html", permanent: false },
    ];
  },
  /* config options here */
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
