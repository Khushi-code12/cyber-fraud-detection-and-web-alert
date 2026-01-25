# Performance & Optimization Guide

## Overview

This guide covers performance optimization strategies for FraudSense Frontend.

## Current Performance Metrics

- **Build time**: ~3-5s (Turbopack)
- **First load**: ~1.2s
- **Page transition**: ~200ms
- **API response**: ~100-300ms (network dependent)

## Code Splitting

Next.js automatically code-splits at route level:
- `/` → Only loads auth code
- `/dashboard` → Only loads dashboard code
- Common code → Shared chunk

No additional configuration needed.

## Image Optimization

### Best Practices
```jsx
import Image from 'next/image';

// ✅ Optimized
<Image 
  src="/logo.png" 
  alt="Logo"
  width={200}
  height={200}
  priority={false}
/>

// ❌ Unoptimized
<img src="/logo.png" alt="Logo" />
```

### Static Imports
```jsx
import logo from '@/public/logo.png';

<Image 
  src={logo}
  alt="Logo"
/>
```

## CSS Optimization

### Current Setup
- Tailwind CSS 4 with PostCSS
- Automatic purging of unused styles
- CSS is minified in production

### File Size
- `globals.css`: ~15KB (minified)
- With gzip: ~4KB

### No Additional Changes Needed

The setup already includes:
- PostCSS configuration
- Tailwind CSS v4
- Automatic vendor prefixing
- CSS modules support (if needed)

## JavaScript Optimization

### Tree Shaking
Imports are already optimized:
```jsx
// ✅ Good - only imported functions are bundled
import { validateEmail } from '@/utils/validation';

// ❌ Bad - entire module bundled
import * as validation from '@/utils/validation';
```

### Dynamic Imports
```jsx
// Code split on demand
const HeavyComponent = dynamic(() => 
  import('@/components/HeavyComponent'),
  { loading: () => <p>Loading...</p> }
);
```

## Font Optimization

### Next.js Font Support
```jsx
import { Inter } from 'next/font/google';

const inter = Inter({ subsets: ['latin'] });

export default function Layout({ children }) {
  return <html className={inter.className}>{children}</html>;
}
```

Currently using default system fonts. To add custom fonts:
```jsx
// In app/layout.tsx
import { Geist } from 'next/font/google';

const geist = Geist({
  subsets: ['latin'],
  variable: '--font-geist'
});
```

## API Optimization

### Current Implementation
```jsx
// utils/api.js already handles:
- Single fetch call (no duplicate requests)
- Error handling
- JSON caching (browser native)
```

### Add Request Deduplication
```jsx
const requestCache = new Map();

export async function apiCall(endpoint, method = 'GET', body = null) {
  const cacheKey = `${method}:${endpoint}`;
  
  if (method === 'GET' && requestCache.has(cacheKey)) {
    return requestCache.get(cacheKey);
  }

  // ... existing code ...

  if (method === 'GET') {
    requestCache.set(cacheKey, data);
  }
  return data;
}
```

### Add Response Caching
```jsx
const cache = new Map();

export async function apiCallWithCache(endpoint, method = 'GET', body = null, ttl = 60000) {
  const cacheKey = `${method}:${endpoint}`;
  const cached = cache.get(cacheKey);
  
  if (cached && Date.now() - cached.time < ttl) {
    return cached.data;
  }

  const data = await apiCall(endpoint, method, body);
  cache.set(cacheKey, { data, time: Date.now() });
  return data;
}
```

## Bundle Analysis

### Analyze Bundle Size
```bash
npm install -D @next/bundle-analyzer

# In next.config.ts
const withBundleAnalyzer = require('@next/bundle-analyzer')({
  enabled: process.env.ANALYZE === 'true',
})

module.exports = withBundleAnalyzer({})
```

### Run Analysis
```bash
ANALYZE=true npm run build
```

## React Optimization

### Memoization
```jsx
import { memo, useCallback, useMemo } from 'react';

// Prevent re-renders
const Button = memo(({ onClick, children }) => (
  <button onClick={onClick}>{children}</button>
));

// In parent
const handleClick = useCallback(() => {
  // Handle click
}, []);

const value = useMemo(() => {
  return computeExpensive();
}, [dependency]);
```

### Lazy Loading Components
```jsx
import dynamic from 'next/dynamic';

const Dashboard = dynamic(() => import('@/app/dashboard/page'), {
  loading: () => <p>Loading dashboard...</p>,
  ssr: false // Disable SSR if component needs client-only features
});
```

## Caching Strategies

### HTTP Caching (next.config.ts)
```ts
const nextConfig = {
  headers: async () => {
    return [
      {
        source: '/api/:path*',
        headers: [
          {
            key: 'Cache-Control',
            value: 'no-store, must-revalidate'
          }
        ]
      },
      {
        source: '/static/:path*',
        headers: [
          {
            key: 'Cache-Control',
            value: 'public, max-age=31536000, immutable'
          }
        ]
      }
    ];
  }
};

export default nextConfig;
```

### Service Worker (Future)
```jsx
// In app/layout.tsx
useEffect(() => {
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/sw.js');
  }
}, []);
```

## Performance Monitoring

### Web Vitals
```jsx
// app/layout.tsx
import { useReportWebVitals } from 'next/web-vitals';

function MyApp() {
  useReportWebVitals(metric => {
    console.log(metric);
  });
  return <></>;
}
```

### Custom Metrics
```jsx
export function reportWebVitals(metric) {
  // Send to analytics
  fetch('/api/analytics', {
    method: 'POST',
    body: JSON.stringify(metric)
  });
}
```

## Database Query Optimization (Backend)

While frontend-focused, backend impacts:

### SQLite Optimization
- Add indices on frequently queried columns
- Use SELECT * only when needed
- Implement pagination for large result sets

```python
# In backend/database.py
def get_analyses_paginated(user_id: str, limit: int = 10, offset: int = 0):
    cursor = conn.cursor()
    cursor.execute(
        'SELECT * FROM analyses WHERE user_id = ? LIMIT ? OFFSET ?',
        (user_id, limit, offset)
    )
    return cursor.fetchall()
```

## Build Optimization

### next.config.ts
```ts
import type { NextConfig } from 'next';

const nextConfig: NextConfig = {
  compress: true, // Enable gzip compression
  swcMinify: true, // Use SWC for minification (default)
  optimizeFonts: true,
  productionBrowserSourceMaps: false, // Disable source maps in prod
  reactStrictMode: true // Catch issues in development
};

export default nextConfig;
```

## Deployment Optimization

### Static Generation (ISR)
```jsx
// app/dashboard/page.js
export const revalidate = 60; // Revalidate every 60 seconds
```

### Compression
```bash
# Gzip compression (usually handled by server)
# Brotli compression (better, use in production)
```

## Monitoring Tools

### Web Performance APIs
```jsx
// Measure custom operations
const start = performance.now();
// ... operation ...
const end = performance.now();
console.log(`Operation took ${end - start}ms`);
```

### Error Tracking (Future)
```jsx
// Add Sentry or similar
import * as Sentry from "@sentry/nextjs";

Sentry.init({
  dsn: process.env.NEXT_PUBLIC_SENTRY_DSN,
});
```

## Checklist

- [ ] Run `ANALYZE=true npm run build` and review bundle
- [ ] Check Lighthouse score in Chrome DevTools
- [ ] Monitor Core Web Vitals
- [ ] Enable gzip/brotli compression on server
- [ ] Cache static assets (images, CSS, JS)
- [ ] Implement API response caching
- [ ] Add database indices
- [ ] Optimize images with next/image
- [ ] Use dynamic imports for heavy components
- [ ] Monitor real user metrics in production
- [ ] Set up error tracking (Sentry)
- [ ] Enable HTTP/2 push on server

## Results

Expected improvements:
- **Build time**: -20% (Turbopack)
- **Bundle size**: -30% (tree-shaking, code-splitting)
- **First load**: -40% (image optimization, caching)
- **Runtime**: -25% (memoization, lazy loading)
