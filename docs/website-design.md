---
title: Website design system
description: "The tokens, components, and rules behind the Atomsk Shell website, and how to add a site-wide notice."
category: Project
order: 23
icon: palette
---

The website is built from a small design system. It keeps the same black, white, and gray identity as the logo and borrows its shapes from the shell: tonal surfaces, rounded corners, one typeface, and short motion. The live reference is the design system page of the website, at `/design/`.

## Principles

| Rule | What it means |
| --- | --- |
| Tone, not lines | Surfaces are separated by four layers of gray. Outlines appear only on form fields and focus rings. |
| Neutral color only | Every color in the styles, components, and code themes has equal red, green, and blue channels. The screenshots are the only color on a page. |
| One typeface | Google Sans Flex, the font the shell itself uses. Monospace is reserved for code blocks. |
| Short motion | 110 and 150 ms with the shell's curves, and none when the visitor prefers reduced motion. |
| Dark first | The site opens in dark unless the visitor chose light. The choice is stored as `atomsk-theme`. |

`tests/test_website.py` enforces the first four rules, plus text contrast of at least 4.5:1 on every surface in both themes.

## Tokens

Tokens live in `website/src/styles/tokens.css`, with a dark set on `:root` and a light set on `:root[data-theme='light']`. Use the semantic names and never a raw color.

| Token | Use |
| --- | --- |
| `--bg`, `--surface-1`, `--surface-2`, `--surface-3` | Page, cards, raised cards and chips, hover and active states |
| `--fg`, `--fg-muted`, `--fg-subtle` | Text and icons, secondary text, decorative text |
| `--accent`, `--on-accent` | Primary actions and the text on them |
| `--r-xs` to `--r-pill` | Corner radii of 6, 10, 16, and 24 px, and a full pill |
| `--s-1` to `--s-8` | Spacing from 4 to 96 px |
| `--t-fast`, `--t-base`, `--ease-out`, `--ease-spring` | Motion timing and curves |

## Components

Astro components in `website/src/components/` emit the `ui-*` classes defined in `components.css`. Prefer them over hand-written markup.

| Component | Purpose |
| --- | --- |
| `Button` | Primary, tonal, or ghost action, as a link or a button |
| `Chip` | Label, filter, or count |
| `IconTile` | Icon on a rounded square, like the shell's toggles |
| `Card` | Tonal container, optionally a link that lifts on hover |
| `Frame` | Screenshot in a rounded frame with optional caption |
| `Callout` | Tonal note that replaces blockquotes |
| `Section` | Page section with a heading and an optional lede |
| `Notices` | Site-wide notices shown above the header |

Page-specific layout goes in `pages.css`, and markdown content is styled in `prose.css`. Code blocks use a custom grayscale Shiki theme from `website/src/lib/code-themes.mjs`, so syntax is told apart by tone, weight, and italics instead of hue.

## Site notices

Notices appear above the header on every page. They live in `website/src/data/notices.json`.

```json
{
  "id": "atomsk-rename",
  "level": "important",
  "message": "hyprism is now atomsk!",
  "href": "/docs/installation/#upgrading-from-hyprism",
  "action": "How to upgrade",
  "date": "2026-12-22",
  "expires": "2027-03-01"
}
```

| Field | Meaning |
| --- | --- |
| `id` | Unique lowercase identifier. Visitors who dismiss a notice do not see it again. |
| `level` | `info` is quiet, `important` is raised, and `urgent` is inverted and announced to screen readers. |
| `message` | The text, kept to one line. |
| `href`, `action` | Optional link and its label. Use a site path or an `https://` address. |
| `date` | Publication date. Newer notices of the same level appear first. |
| `expires` | Optional last day to show the notice. It is applied when the site is built. |

At most three notices are shown at once, highest level first. Dismissals are stored in the browser as `atomsk-dismissed-notices`. Change the `id` to show a rewritten notice to everyone again.
