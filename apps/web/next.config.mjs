/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // Independent QA servers must not overwrite another dev server's chunks.
  distDir: process.env.SJD_NEXT_DIST_DIR || '.next',
  ...(process.env.SJD_NEXT_DIST_DIR ? {
    onDemandEntries: { maxInactiveAge: 60 * 60 * 1000, pagesBufferLength: 100 },
  } : {}),
  // 계산·문장은 전부 서버(API)에 있다. 클라이언트로 내리지 않는다.
  env: {
    NEXT_PUBLIC_API_BASE: process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000",
  },
};
export default nextConfig;
