---
name: optimize-web-fonts
description: Use when asked to speed up web font loading, reduce font downloads, or subset fonts while preserving the site's appearance.
---

Make this site's web fonts load faster without changing how anything looks. Don't touch font-display or the fallback fonts.

Measure first: the size of each font file and the font bytes each page loads. Then find out what the site actually uses, which characters, weights, axis ranges and OpenType features, and cut each font down to that.

Split each font into two files: a small core that gets preloaded, and an extended file behind unicode-range that only downloads when a page needs it.

Pixel-diff the pages before and after and explain every visible difference. When you're done, tell me the bytes before and after, per font and per page.
