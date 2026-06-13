/** @type {import('next').NextConfig} */
const nextConfig = {
  // Points to your FastAPI backend. Change this to your Render URL when deployed.
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
}

module.exports = nextConfig
