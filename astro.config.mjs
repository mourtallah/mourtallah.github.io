import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

export default defineConfig({
  site: 'https://www.mourtallah.com',
  integrations: [sitemap()],
  markdown: {
    shikiConfig: {
      themes: {
        light: 'github-light',
        dark: 'github-dark',
      },
    },
  },
  redirects: {
    // Legacy mourtallah.com post directories (serves both / and /index.html on GitHub Pages)
    '/blogs/WhatWeLeaveBehind/': '/blog/what-we-leave-behind/',
    '/blogs/GlobalWealth/': '/blog/global-wealth-and-longevity/',

    // Legacy mourtallah.bearblog.dev routes
    '/getting-started/': '/blog/getting-started/',
    '/what-we-leave-behind/': '/blog/what-we-leave-behind/',
    '/the-go-giver/': '/library/the-go-giver/',
    '/daily_notes_1/': '/daily-log/core-kubernetes/',
    '/feed/': '/feed.xml',
  },
});
