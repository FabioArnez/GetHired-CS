# Vendored front-end libraries

The GUI (`python gym.py gui`) loads these local copies, so it works offline. They were downloaded unmodified on
2026-09-30 (the C++ and Rust modes and the `simple` add-on on 2026-12-25). Every library is MIT-licensed; its licence text is included next to it.

| Library | Version | Source | Licence |
|---|---|---|---|
| CodeMirror (editor, Python, C-like and Rust modes, `matchbrackets`, `foldcode` and `simple` add-ons, `material-darker` theme) | 5.65.16 | https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/ | MIT, `codemirror/LICENSE` |
| marked (Markdown rendering) | 4.3.0 | https://cdnjs.cloudflare.com/ajax/libs/marked/4.3.0/ | MIT, `marked/LICENSE.md` |
| KaTeX (maths rendering, `auto-render`, WOFF2 fonts only) | 0.16.9 | https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/ | MIT, `katex/LICENSE` |

Licence texts come from the same versions on npm (via jsdelivr). To upgrade a library, download the new files to the
same paths (or update the paths in `gymlib/web/index.html`), refresh this table, and check the page.

## Files (size in bytes, first 16 hex digits of SHA-256)

| File | Bytes | SHA-256 |
|---|---:|---|
| `codemirror/LICENSE` | 1,113 | `168a4becc968f500` |
| `codemirror/addon/edit/matchbrackets.min.js` | 3,096 | `f359c5f395a2a081` |
| `codemirror/addon/fold/foldcode.min.js` | 2,545 | `6b016fd8f021c53a` |
| `codemirror/addon/mode/simple.min.js` | 4,026 | `9c31d15000adff2a` |
| `codemirror/codemirror.min.css` | 6,037 | `11077112ab6955d2` |
| `codemirror/codemirror.min.js` | 170,535 | `f102bb61fb2ac45c` |
| `codemirror/mode/clike/clike.min.js` | 20,978 | `a1a4c6ff910646e0` |
| `codemirror/mode/python/python.min.js` | 6,500 | `6d19a4ba8b05a354` |
| `codemirror/mode/rust/rust.min.js` | 2,388 | `fcc31f417a2f4df2` |
| `codemirror/theme/material-darker.min.css` | 2,133 | `36f7867d65852095` |
| `katex/LICENSE` | 1,107 | `766ccc1f306c885a` |
| `katex/contrib/auto-render.min.js` | 3,478 | `9cb8dacfc086c296` |
| `katex/fonts/KaTeX_AMS-Regular.woff2` | 28,076 | `0cdd387c9590a1a9` |
| `katex/fonts/KaTeX_Caligraphic-Bold.woff2` | 6,912 | `de7701e42cf1f4cf` |
| `katex/fonts/KaTeX_Caligraphic-Regular.woff2` | 6,908 | `5d53e70ad607c235` |
| `katex/fonts/KaTeX_Fraktur-Bold.woff2` | 11,348 | `74444efd593c005e` |
| `katex/fonts/KaTeX_Fraktur-Regular.woff2` | 11,316 | `51814d270d06ff02` |
| `katex/fonts/KaTeX_Main-Bold.woff2` | 25,324 | `0f60d1b897938ec9` |
| `katex/fonts/KaTeX_Main-BoldItalic.woff2` | 16,780 | `99cd42a3c072d918` |
| `katex/fonts/KaTeX_Main-Italic.woff2` | 16,988 | `97479ca6cce906ab` |
| `katex/fonts/KaTeX_Main-Regular.woff2` | 26,272 | `c2342cd8b869e017` |
| `katex/fonts/KaTeX_Math-BoldItalic.woff2` | 16,400 | `dc47344dbb6cb5b6` |
| `katex/fonts/KaTeX_Math-Italic.woff2` | 16,440 | `7af58c5ec8f132a2` |
| `katex/fonts/KaTeX_SansSerif-Bold.woff2` | 12,216 | `e99ae51144bf1232` |
| `katex/fonts/KaTeX_SansSerif-Italic.woff2` | 12,028 | `00b26ac825e20950` |
| `katex/fonts/KaTeX_SansSerif-Regular.woff2` | 10,344 | `68e8c73ef42afd3c` |
| `katex/fonts/KaTeX_Script-Regular.woff2` | 9,644 | `036d4e95149b69ff` |
| `katex/fonts/KaTeX_Size1-Regular.woff2` | 5,468 | `6b47c40166b6dbe2` |
| `katex/fonts/KaTeX_Size2-Regular.woff2` | 5,208 | `d04c54219f9eaec6` |
| `katex/fonts/KaTeX_Size3-Regular.woff2` | 3,624 | `73d591271b160496` |
| `katex/fonts/KaTeX_Size4-Regular.woff2` | 4,928 | `a4af7d414440a1c1` |
| `katex/fonts/KaTeX_Typewriter-Regular.woff2` | 13,568 | `71d517d67827787c` |
| `katex/katex.min.css` | 23,196 | `505d5f829022bb7b` |
| `katex/katex.min.js` | 277,038 | `dc84b296ec3e884d` |
| `marked/LICENSE.md` | 2,942 | `8e3a3f82f59a6095` |
| `marked/marked.min.js` | 49,718 | `c68075672d976e47` |
