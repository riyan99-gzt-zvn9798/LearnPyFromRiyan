# Luxury redesign: design and plan

Approved by the user on 25 December 2026: the design as proposed in chat, with all three looks kept and a simple theme selector.
This file is outside `docs/`, because `docs/` is the published site.
The site as it was: `backup/before-redesign-2026-12-25.zip`.

## Why

A visitor should trust the site before reading a word. Learners should still be able to read and work for an hour.

## Goals

- Splash screen, about 2 seconds, once per visit. A click, key or scroll skips it.
- Motion graphics on the home page only: a ribbon of listing paper in 3D, printed with real output from the lessons, gold foil on the back. It reacts to the pointer and feeds as you scroll.
- Module cards of glass that stack while scrolling. Headings and code boxes glide in. A thin line shows how far you've read.
- Glass: top bar, side menu, search, theme list, cards, buttons.
- Three looks and a selector: Emerald, Black and gold, Frosted glass.
- Headline font Marcellus. Lessons and code keep Atkinson Hyperlegible.

## Not goals

- No change to lessons, exercises, addresses, or saved progress.
- No framework, no new library. Everything still works when `docs/index.html` is opened by double-clicking.

## What would make it a failure

Text that's hard to read over glass, a splash that comes back on every click, slow scrolling on lessons, or content that stays hidden when a script fails.

## Approaches

1. **Restyle the existing files and add two small scripts (chosen).** Keeps the site static and light. The 3D ribbon is written directly in WebGL.
2. Three.js and GSAP. Faster to write, but about 200 KB more on each first visit, from another server, for one ribbon and a few effects.
3. Rebuild in a framework. Would risk 234 checked pages for no visible gain.

## Decisions

- `data-look` is `emerald`, `gold` or `frost`. `data-theme` stays `dark` or `light`, so the existing styles and checks go on working. Saved `dark` becomes emerald, saved `light` becomes frost. Without a choice, the system decides.
- Frosted glass is the light mode. The selector replaces the light/dark button.
- "One visit" ends after 30 minutes without opening or leaving a page.
- Blur only on a few large surfaces. Code, output and long text sit on (nearly) solid colour.
- Nothing is hidden unless the script that shows it again is running, and only if it's below the screen at that moment.
- On the home page the side menu is a drawer that starts closed. Elsewhere it works as before.
- `prefers-reduced-motion`: no splash, no glide, the ribbon is a still picture.
- No WebGL: the home page shows without the ribbon, and without errors.

## Files

| File | Change |
|---|---|
| `site/style.css` | Three palettes, glass, splash, home page, stack |
| `site/app.js` | Theme selector, drawer on the home page, progress on module cards |
| `site/motion.js` | New. Splash, reading line, glide, stack, lit sentence, light on glass |
| `site/ribbon.js` | New. The 3D ribbon, home page only |
| `tools/site/build.py` | New frame parts, home page, real samples |
| `tools/site/browser_check.py` | New behaviour, plus checks for looks, contrast, splash and hidden content |

## Tasks

- [x] 1. Three looks and the selector. Check: contrast of every text colour is at least 4.5 in each look; the choice survives a page change; old choices carry over.
- [x] 2. Glass and type on every page. Check: `browser_check.py` finds no sideways scrolling at 1280, 375 and 320.
- [x] 3. Splash. Check: plays on the first page, not on the second, ends by itself, can be skipped, never with reduced motion.
- [x] 4. Home page and ribbon. Check: every lesson, how-to and syntax page is still linked; works without WebGL.
- [x] 5. Scroll effects. Check: at the end of every page nothing is left invisible; smooth in the browser.
- [x] 6. All checks: `check.py`, `browser_check.py`, and a look at desktop and phone in three looks.
