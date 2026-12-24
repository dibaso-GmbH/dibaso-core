// Static build (plan 209): every route falls back to index.html; pnpm dev proxies /api/backend/agent and /api/backend to the same upstreams as the Caddyfile of the image, with its methods and its removed request headers, but without its Origin, body, escaped-slash and response header rules.
import { defineConfig, type ProxyOptions } from 'vite';
import { sveltekit } from '@sveltejs/kit/vite';
import adapter from '@sveltejs/adapter-static';

function upstream(prefix: string, target: string, methods: string[]): ProxyOptions {
  return {
    target,
    changeOrigin: true,
    rewrite: (path) => path.slice(prefix.length),
    bypass: (req) => (methods.includes(req.method ?? '') ? undefined : false),
    configure: (proxy) =>
      proxy.on('proxyReq', (req) => {
        req.removeHeader('cookie');
        req.removeHeader('accept-language');
      })
  };
}

export default defineConfig({
  plugins: [sveltekit({ adapter: adapter({ fallback: 'index.html' }) })],
  server: {
    proxy: {
      '/api/backend/agent': upstream('/api/backend/agent', process.env.DIBASO_AGENT_API_BASE_URL || 'http://agent-api:8020', ['GET', 'POST']),
      '/api/backend': upstream('/api/backend', process.env.DIBASO_API_BASE_URL || 'http://core-api:8010', ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'])
    }
  }
});
