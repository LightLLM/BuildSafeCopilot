/** @type {import('next').NextConfig} */
const nextConfig = {
  experimental: {
    // Remove the deprecated appDir option
  },
  // Set the correct root directory for Turbopack
  turbopack: {
    root: __dirname
  }
}

module.exports = nextConfig




