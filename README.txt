SAMI LOCAL CHATBOT

HOW TO START (Windows)
1. Extract this ZIP to a folder.
2. Double-click START CHATBOT.bat. Keep its window open while chatting.
3. Open http://localhost:8010/local-chat.html in Chrome or Edge.
4. Choose an AI model and click Load local model. The first run needs internet to download it.

REQUIREMENTS
- Python 3 available as either "py" or "python" in Command Prompt.
- Chrome or Edge.
- Internet for the initial model and OCR downloads.
- No API key is needed for local AI chat. YouTube music search needs a YouTube Data API v3 key.

MODELS AND SPECIALIST HELP
- Compact Qwen2.5 0.5B is the fastest and remains the default.
- Qwen2.5 1.5B is a larger general model. Its quantized weights are about 1.8 GB; the first download can take a while.
- Qwen2.5 Coder 3B is a coding-focused option, loads with one CPU thread, and needs substantially more memory and download time. If it reports an Aborted/WASM error while loading, close other memory-heavy apps and retry, or use the 1.5B/0.5B model. Detailed mode changes reply length after loading; it does not help a model-load memory failure.
- Choose Coding expert, Math tutor, Science coach, or Study coach under Expert focus. These options adjust the instructions sent to the model; they do not add knowledge to the model or guarantee correct answers.
- The built-in calculator evaluates basic arithmetic, powers, parentheses, pi, e, square roots, and common trigonometric/log functions locally. Trigonometric functions use radians.

EXTRA CHAT TOOLS
- Replies display Markdown-style headings, lists, inline code, and fenced code blocks with a Copy code button.
- Chats auto-save in this browser. Save chat keeps named local copies; Load saved restores them. Export JSON and Import JSON move conversations between browsers/devices. Existing text export is still available.
- Search filters messages in the current conversation. Regenerate asks the model for another version of the last answer.
- Custom assistant instructions are stored in this browser and added to the system prompt.
- Ctrl+K focuses the message box; Ctrl+Enter sends.
- Use the Chat, Browser, Music, Tools, Library, and Settings tabs to switch between SAMI's areas. Browser searches show results inside SAMI; choose a result to view its http/https page in the embedded viewer, and save bookmarks. Some websites block embedding or require browser sign-in; use Open outside SAMI for those pages.
- Music uses a YouTube-style search layout with larger result thumbnails and details, embedded playback, fullscreen, and video/playlist link playback. Open Search setup to add or change the YouTube API key.
- Tools includes a local math calculator, message search, screen sharing and solving, chat actions, and prompt templates. Library includes named chat saves, JSON import/export, and an autosaving private scratchpad with text download.
- Settings lets you choose the model, speed, assistant style, and specialist focus; customize theme, accent, background dim, text size, message width, and corner shape; and toggle compact layout, animation, intro, Enter-to-send, and auto-scroll. Preferences save in this browser.

MODEL LIMITS AND PRIVACY
- Larger models may be more capable, but local CPU inference is slower and requires more memory. Select a model before loading it; the model choice is locked until the page is reloaded.
- Specialist modes are prompt guidance, not extra training or live internet search. Check generated code and math, especially before using them in production or high-stakes work.
- Chats, named saves, and custom instructions use this browser's local storage. They are not uploaded by the local Python server. The first model download and the existing OCR tool do use internet/CDN downloads.
- To enable YouTube search, create a Google Cloud project, enable YouTube Data API v3, create an API key, and restrict it to YouTube Data API v3. Paste the key into SAMI's YouTube music panel. Google requires an API key for public video search results; the default quota allows 100 search requests per day per project.
- The API key is saved in this browser's local storage and sent to the local server only when searching; the server forwards the search to Google. Restrict the key to YouTube Data API v3 and don't share it.
- Search results play through YouTube's official embedded player. Some videos disable embedding or are unavailable in certain regions. Video thumbnails are proxied by the local server and not saved.

To stop the local server, close its window or press Ctrl+C there.
