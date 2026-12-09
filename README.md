<div align="center">

<img src="assets/sami-logo.png" alt="SAMI — neon cat logo" width="170" />

<h1>S A M I</h1>

<p><strong>Your local AI companion. No cloud inference. No API keys. Zero excuses.</strong></p>

<p>Chat · Browser · Music · Tools · Library · Settings — one HTML file, one Python stub, one very stylish cat.</p>

<p>
<a href="https://github.com/DatSciX/SAMI-Bot"><img src="https://img.shields.io/badge/INFERENCE-ON--DEVICE-0e7490?style=for-the-badge&amp;labelColor=07070d" alt="On-device inference"></a>
<a href="https://github.com/DatSciX/SAMI-Bot"><img src="https://img.shields.io/badge/CHAT%20API%20KEYS-NONE-be185d?style=for-the-badge&amp;labelColor=07070d" alt="No API keys"></a>
<a href="https://www.python.org/"><img src="https://img.shields.io/badge/PYTHON-3.x%20STDLIB-4d7c0f?style=for-the-badge&amp;labelColor=07070d" alt="Python 3 stdlib"></a>
<a href="https://github.com/huggingface/transformers.js"><img src="https://img.shields.io/badge/TRANSFORMERS.JS-3.8.1-6d28d9?style=for-the-badge&amp;labelColor=07070d" alt="Transformers.js 3.8.1"></a>
</p>

<p><sub>MIAMI // NEON DISTRICT — the cat is in. 🐈‍⬛🌴</sub></p>

</div>

![SAMI in its natural habitat — a neon cat, a rooftop lounge, a city that never powers down](assets/sami-hero.jpg)

> **TL;DR** — Double-click **`START CHATBOT.bat`**, open `http://localhost:8010/local-chat.html`, pick a model, hit **Load local model**. The first run pulls weights from the internet; after that every token is generated on your CPU, inside your browser.

---

## ▚ JACK IN

```text
1.  Unzip the folder anywhere you like.
2.  Double-click  START CHATBOT.bat   ← keep this window open
3.  Open          http://localhost:8010/local-chat.html
4.  Pick a model → click "Load local model" → talk to the cat.
```

| Need | Detail |
|:--|:--|
| **Runtime** | Python 3, available as `py` or `python` on PATH |
| **Browser** | Chrome or Edge (Chromium-based) |
| **GPU** | Not required — inference runs on your CPU |
| **First run** | Needs internet: model weights + JS libraries download once |
| **After that** | Inference stays on-device; Browser, music search and the first OCR run still need network |

Prefer the terminal? `py run-local-chat.py 8010` does the same thing. Change `8010` for a different port.

---

## ▚ WHY THIS EXISTS

Most "local AI" demos are a wrapper around somebody else's API. SAMI is the opposite.

- **The model lives in your browser.** Qwen2.5 weights are pulled as ONNX, quantized to `q4`, and executed with Transformers.js on WebAssembly — up to 4 threads (Coder 3B is pinned to one), proxied into a worker so the UI stays alive.
- **The server is a stub, not a service.** `run-local-chat.py` is stdlib-only `ThreadingHTTPServer`. It serves static files and proxies four narrow routes — YouTube search, video info, thumbnails, and a DuckDuckGo web search. It never sees your conversation.
- **Nothing to install.** No `pip install`, no Docker, no venv, no lockfile. Copy the folder, run the `.bat`.

---

## ▚ ARSENAL

Six decks. The model powers the conversation; the rest are local utilities that hand work back to it.

| Deck | What it does |
|:--|:--|
| **◉ Chat** | Markdown replies with headings, lists, inline code and fenced blocks with **Copy code**. Auto-saved history, named saves, JSON import/export, message search, regenerate, custom system instructions. |
| **▣ Browser** | Search the web and read it without leaving SAMI. The local server queries DuckDuckGo's HTML endpoint, parses the results, and pages open in a sandboxed in-app viewer with a bookmark bar. Sites that refuse to be framed (YouTube, Google) get an "open outside SAMI" panel instead of a blank window. |
| **♫ Music** | YouTube search and playback inside SAMI — official embedded player, thumbnails proxied by the local server, fullscreen, plus direct video/playlist link support. Bring your own YouTube Data API v3 key. |
| **⚒ Tools** | Local calculator (`+ − × ÷`, powers, parentheses, `pi`, `e`, `sqrt`, `sin`, `cos`, `tan`, `log`, `ln` — radians), find-in-chat, export/copy/regenerate/clear, conversation stats, and a prompt lab (code review, step-by-step math, project build, quiz me). |
| **▤ Library** | Up to 30 named chat snapshots, JSON round-trip for moving conversations between machines, and an autosaving private scratchpad with plain-text download. |
| **⚙ Settings** | Model, performance mode, personality, specialist focus, custom instructions, theme (SAMI charcoal / Forest / Ocean / Violet), accent colour, background dim, text size, message width, corner radius, compact mode, motion, intro splash, Enter-to-send, auto-scroll. |

**Share tab & solve** — share one browser tab and SAMI OCRs a single snapshot with Tesseract.js (`eng`), then explains what it read. One frame, no continuous capture.

**Keyboard** — `Ctrl+K` focus input · `Ctrl+Enter` send · `Shift+Enter` newline.

---

## ▚ MODEL MATRIX

Pick before you load. The choice locks until you reload the page.

| Model | Checkpoint | Profile | Notes |
|:--|:--|:--|:--|
| **Compact · 0.5B** | `onnx-community/Qwen2.5-0.5B-Instruct` | Fastest, default | Best on low-RAM machines and older laptops |
| **Smarter general · 1.5B** | `onnx-community/Qwen2.5-1.5B-Instruct` | Higher quality | ≈1.8 GB of quantized weights — first load takes a while |
| **Coding specialist · 3B** | `onnx-community/Qwen2.5-Coder-3B-Instruct` | Code-heavy work | Deliberately loads on **one** CPU thread; needs substantially more memory and download time, and may abort on constrained machines — fall back to 1.5B / 0.5B |

**Performance mode** trades answer length and memory for speed:

| Mode | Max new tokens | History turns |
|:--|--:|--:|
| Low-end · fastest | 96 | 2 |
| Balanced | 192 | 5 |
| Detailed · slower | 320 | 8 |

Sampling is `temperature 0.7`. **Personality** (friendly / tutor / coding partner / creative) and **Expert focus** (general / coding / math / science / study) change the *system prompt* — they steer tone and method. They do **not** add knowledge, tools, or training to the model, and they do not guarantee correct answers.

---

## ▚ ARCHITECTURE

```text
┌───────────────────────────────── BROWSER ──────────────────────────────────┐
│ local-chat.html                                                            │
│   ├── Transformers.js 3.8.1 → ONNX Runtime WASM · q4 weights               │
│   │     ≤ 4 CPU threads · Coder 3B = 1 · proxy worker · SAB                │
│   ├── localStorage: chats · saves · notes · prefs · API keys               │
│   └── Tesseract.js 6 → OCR of one shared tab snapshot                      │
└───────────────▲───────────────────────────────────────┬────────────────────┘
                │ HTTP 127.0.0.1:8010                   │ one-time / on demand
┌───────────────┴────────────────┐           ┌──────────▼────────────────────┐
│ run-local-chat.py              │           │ cdn.jsdelivr.net (libraries)  │
│   stdlib ThreadingHTTPServer   │           │ huggingface.co (weights)      │
│   static files + COOP / COEP   │           └───────────────────────────────┘
│   /browser-search              │────▶ html.duckduckgo.com
│   /youtube-search              │────▶ youtube.googleapis.com
│   /youtube-info · /thumb       │────▶ oembed · i.ytimg.com
└────────────────────────────────┘
```

Why the headers matter: the server sends `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: credentialless`, which unlocks cross-origin isolation → `SharedArrayBuffer` → multi-threaded WASM inference. Open the HTML file directly from disk and Chromium falls back to a single thread. **Always go through the local server.** The Browser deck's iframe is sandboxed without `allow-same-origin`, so a page you view cannot reach SAMI's storage, cookies or model.

The proxy routes are deliberately narrow. YouTube search: 12 KB body, 100-character query, 256-character key, video IDs matched against `[A-Za-z0-9_-]{11}`, 15 s timeout. Web search: 4 KB body, 200-character query, 2 MB response cap, 15 s timeout. Images stream with `no-store` and are never written to disk; a 403/quota error from Google comes back as a readable message instead of a stack trace.

---

## ▚ WHAT LEAVES YOUR MACHINE

| Destination | When | What |
|:--|:--|:--|
| `huggingface.co` | First model load (and once per model) | ONNX weight download |
| `cdn.jsdelivr.net` | First page load / first OCR | `transformers.js`, `tesseract.js` |
| `youtube.googleapis.com` | Only when you search music | Your query + your API key (forwarded by the local server) |
| `youtube.com/oembed`, `i.ytimg.com` | Only for the video you open | Public video ID |
| `html.duckduckgo.com` | Only when you search in Browser | Your query text — no key, no identifier |
| The page you open in Browser | Only for the page you open | Loaded straight by your browser, not relayed by the server |

Chat messages, named saves, scratchpad notes, custom instructions and preferences live in **this browser profile's localStorage**. They are never POSTed to the Python server. If you sync that browser profile, you are syncing your chats — treat it accordingly. The YouTube key is also stored in localStorage; if that is unacceptable, leave the Music deck alone.

---

## ▚ LIMITS (READ THIS, IT IS THE HONEST PART)

- **This is not a frontier model.** A 0.5B–3B model on CPU is a capable assistant for rewriting, explaining, drafting and light code — and it will confidently get things wrong. Verify code and math before you ship it.
- **Speed is CPU-bound.** Multi-core WASM helps; it does not make a laptop into a datacentre. Detailed mode is slower and hungrier.
- **Model choice is locked after load.** Reload the page to switch.
- **The Browser deck is a viewer, not a browser.** Any site that sends `X-Frame-Options` or a `frame-ancestors` policy will refuse to render; SAMI detects YouTube/Google/DuckDuckGo and offers *Open outside SAMI*, but it cannot detect every site. Search results come from DuckDuckGo's HTML endpoint — not an official API — so it rate-limits, and it is not a crawler.
- **OCR is English-only** and reads one snapshot of one tab — not a live screen feed.
- **Music search needs a Google Cloud project.** Enable YouTube Data API v3, create a key, restrict it to that API. The default quota allows roughly 100 searches/day per project. Some videos block embedding.
- **Automated smoke tests:** run `python -m unittest discover -s tests -v` from the repository root. GitHub Actions runs these checks on Windows and Linux. They cover static assets, isolation headers, route wiring, invalid requests and launcher packaging; browser inference, OCR and live external services still require manual testing.

---

## ▚ TROUBLESHOOT

| Symptom | Fix |
|:--|:--|
| `Python could not start the chatbot server` | Install Python 3 and make sure `py` or `python` resolves in a fresh terminal |
| Model load fails with an out-of-memory / WASM abort | Close other memory-heavy apps, or drop to the 1.5B or 0.5B model |
| Replies are painfully slow | Switch performance mode to **Low-end**, or use the 0.5B model |
| Browser console warns about threads / `SharedArrayBuffer` | You opened the file directly — serve it via `run-local-chat.py` instead |
| Music search returns 403 | The key is wrong, restricted incorrectly, or the daily quota is spent |
| Port 8010 already in use | `py run-local-chat.py 8020`, then open `localhost:8020` |
| Page loads but no background image or avatar | The images must sit next to `local-chat.html` — copy the whole folder, not one file |

---

## ▚ REPO MAP

```text
SAMI-Bot/
├── local-chat.html        ← the entire client: UI, styling, inference, storage
├── run-local-chat.py      ← stdlib server: static + YouTube routes + COOP/COEP
├── START CHATBOT.bat      ← Windows launcher (py → python fallback)
├── chat-logo.png          ← official app logo (favicon, header, welcome screen)
├── chat-background.png    ← dark grain app backdrop
├── README.txt             ← plain-text quickstart shipped inside the ZIP
├── README.md              ← you are here
└── assets/
    ├── sami-logo.png      ← logo, @512
    ├── sami-logo@256.png
    ├── sami-logo@128.png
    └── sami-hero.jpg      ← README hero banner
```

---

## ▚ LICENSE

No license file ships with this package, so default copyright applies — all rights reserved. Add a `LICENSE` before redistributing or accepting outside contributions.

<div align="center">

```text
▓▒░  NO CLOUD. NO SUBSCRIPTION. NO TELEMETRY. JUST A CAT.  ░▒▓
```

<sub>Built local-first · Miami // Neon District</sub>

</div>
