import { defineConfig } from 'astro/config';
import { unified } from '@astrojs/markdown-remark';
import { remarkDocLinks } from './src/lib/remark-doc-links.ts';
import { remarkMermaid } from './src/lib/remark-mermaid.ts';
import { atomskDark, atomskLight } from './src/lib/code-themes.mjs';

export default defineConfig({
  site: process.env.SITE_URL || undefined,
  markdown: {
    processor: unified({ remarkPlugins: [remarkMermaid, remarkDocLinks] }),
    shikiConfig: {
      themes: { light: atomskLight, dark: atomskDark },
      defaultColor: false,
      wrap: true,
    },
  },
});
