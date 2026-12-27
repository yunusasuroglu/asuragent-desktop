# AsurAgent

**A desktop AI workspace for chat, website content work, browser-based checks, and product research.**

AsurAgent brings an AI chat, a visible in-app browser, and practical website workflows into one Windows desktop application. Use a hosted AI provider with your own API key, or connect a local Ollama model. Keep the browser work visible while the agent reads pages and interacts with their on-screen controls.

> **Free to use:** AsurAgent is free to run from source. Ollama and local Piper speech can run without paid API usage. Hosted AI, voice recognition, and optional ElevenLabs speech require provider credentials and may have their own limits or costs. Free quotas and pricing depend on each provider.

## Screenshot

<!-- Add your application screenshot at this path, or change the path to match your image. -->

![AsurAgent desktop application](dashboard.jpeg)

## What you can do

### Chat

Ask questions, draft or revise text, brainstorm, and give the agent tasks in natural language. Chat replies use the selected provider and model. The selected application language guides the reply language unless your request asks for a different one.

### Content Editor

Open an admin or content page in AsurAgent’s embedded browser, describe the content you need, and let the agent inspect the visible page for suitable text fields. It can generate content and fill accessible form controls such as text inputs, text areas, select menus, and editable regions. You can choose whether the agent should click a matching Save or Update control automatically.

The editor searches up to 30 same-site pages for an accessible content form. Its current generation prompt asks for Turkish content, so review or adapt the result when you need another language. Login-protected pages must be opened and signed in to by you first. Website-specific controls, rich editors, and unusual forms may need manual review.

### Bug Scanner

Enter a website URL to inspect pages on the same site. The scanner follows discovered links and collects visible page text, browser console errors, and failed fetch/XHR responses. The AI turns this evidence into a report with severity and suggested fixes, while distinguishing confirmed browser errors from possible usability issues.

The current crawl is capped at 30 pages. Results depend on what the embedded browser can load; the scanner is an aid for review, not a replacement for a full automated test suite.

### Product and Competitor Analysis

Provide your product or website URL, up to five competitor URLs, and a question or analysis brief. AsurAgent gathers public page text and asks the selected AI model to compare positioning, audience, visible features, content, user experience, strengths, weaknesses, and practical opportunities.

The analysis is grounded in the page content collected by the app. It does not independently verify private metrics such as traffic, revenue, or market share, and it marks gaps where the pages do not provide evidence. The current crawl collects up to eight pages per supplied site.

### Settings

Choose an AI provider and model, enter provider API keys, select a speech engine, configure optional ElevenLabs voices, and choose the Gemini image model. Settings are saved locally in `config.json`.

Available AI providers in the current app:

- **Gemini** — Gemini Flash and Pro options
- **OpenAI** — models configured in the app
- **Claude** — Sonnet and Opus options configured in the app
- **Groq** — hosted models configured in the app; also used for voice transcription
- **Ollama (Local)** — run a model on your computer without a hosted AI API key

Provider model availability can change. Check the provider’s current documentation and account access if a configured model is unavailable. Do not commit `config.json` or publish API keys.

### Language Selection

The interface supports **English, German, and Turkish**. Select the language in the sidebar. The choice also guides generated reports and AI responses. ElevenLabs voice IDs can be configured separately for each of these languages.

### Model Selection

Choose a provider and then one of its configured models from the sidebar. The model selection applies to chat and the AI-powered content, scan, and analysis workflows. Ollama models need to be installed locally and available to the Ollama service before use.

### Voice Assistant

Use push-to-talk from the persistent voice assistant in the sidebar. The animated waveform shows when the assistant is listening, thinking, or speaking. Voice commands can ask questions or start actions such as opening a URL in the in-app browser, filling content on the current page, scanning a site, or starting an analysis.

- **Voice recognition:** requires a Groq API key and a working microphone. Audio is sent to Groq for transcription.
- **Piper (Local):** local text-to-speech. English, German, and Turkish Piper model files can be placed in the expected local model folder; the runtime and model files are not included in this source repository.
- **ElevenLabs:** optional hosted text-to-speech; provide an API key and a voice ID for each language you want to use.
- **Windows:** uses the Windows speech voice available on the computer.

The voice assistant is push-to-talk; it does not continuously listen in the background.

## Installation

### Requirements

- Windows 10 or Windows 11
- Python 3.10 or newer
- Internet access for hosted AI providers and websites
- A provider API key for hosted AI features, or [Ollama](https://ollama.com/) with a downloaded model for local AI

### Run from source

1. Clone or download this repository and open a terminal in the project folder.

   ```powershell
   git clone <repository-url>
   cd asuragent
   ```

2. Create and activate a virtual environment.

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install the Python dependencies.

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Start AsurAgent.

   ```powershell
   python agent.py
   ```

5. Open **Settings**, choose a provider and model, and add the required API key. For local AI, install and start Ollama, then pull a model that matches an available Ollama option. Save your settings.

### Optional voice setup

- Push-to-talk transcription needs a Groq API key in Settings and microphone access in Windows.
- Piper works only when the Piper runtime executable and the selected language model files are present in `piper_runtime/piper/` and `models/piper/`. These large runtime/model files are excluded from Git; install or copy compatible files locally if you want Piper speech.
- For ElevenLabs, select it as the speech engine and enter an API key plus the matching English, German, and/or Turkish Voice ID.

## Privacy and API keys

Provider keys and app preferences are stored in the local `config.json` file. Keep that file private and out of source control. When you use hosted AI or voice services, the relevant prompts, page text, or audio are sent to the selected provider for processing. Local Ollama inference and Piper speech can avoid sending those specific tasks to a hosted AI or speech service.

## Project structure

```text
asuragent/
├── agent.py             # Desktop application
├── config.example.json  # Example local configuration
├── requirements.txt     # Python dependencies
├── models/piper/        # Optional local Piper voice models (not tracked)
└── piper_runtime/       # Optional Piper runtime (not tracked)
```

## License

AsurAgent’s original code is licensed under the [MIT License](LICENSE). Third-party dependencies and components, including files under `vendor/`, remain subject to their own license terms and notices.
