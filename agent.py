import datetime
import base64
import io
import math
import json
import os
import random
import re
import subprocess
import tempfile
import threading
import queue
import sys
import time
import uuid
import wave
import tkinter as tk
from collections import deque
from urllib.parse import urldefrag, urljoin, urlparse
import customtkinter as ctk
import ollama
import requests

VENDOR_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor")
if VENDOR_DIR not in sys.path:
    sys.path.insert(0, VENDOR_DIR)
try:
    from tkwebview import TkWebview
except Exception:
    TkWebview = None
try:
    import sounddevice as sd
except Exception:
    sd = None

# Tema Ayarları
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG_MAIN = "#0f1117"
BG_SIDEBAR = "#161b22"
BG_CARD = "#1c212b"
BG_INPUT = "#222834"
ACCENT = "#3b82f6"
ACCENT_HOVER = "#2563eb"
TEXT_PRIMARY = "#f1f5f9"
TEXT_MUTED = "#94a3b8"
SUCCESS = "#22c55e"
WARNING = "#f59e0b"
CONFIG_FILE = "config.json"
PIPER_EXE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "piper_runtime", "piper", "piper.exe")
PIPER_MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "piper")

PROVIDER_MODELS = {
    "Gemini": ["gemini-2.5-flash", "gemini-2.5-pro"],
    "OpenAI": ["gpt-6-luna", "gpt-6.3-astra"],
    "Claude": ["claude-sonnet-5", "claude-opus-5", "claude-sonnet-4-6"],
    "Groq": ["openai/gpt-oss-120b", "qwen/qwen3-8-27b", "openai/gpt-oss-20b"],
    "Ollama (Local)": ["qwen2.5:1.5b", "qwen2.5:0.5b"],
}

APP_TEXT = {
    "en": {
        "ready": "Ready", "responding": "Responding...", "analyzing": "Analyzing...", "error": "Error", "you": "You", "chat_cleared": "Chat cleared.", "listening": "Listening...", "thinking": "Thinking...", "speaking": "Speaking...",
        "listen_on": "Pause microphone", "listen_off": "Start listening", "assistant": "ASUR VOICE ASSISTANT",
        "voice_key": "Groq API key enables voice commands.", "tts_label": "Speech output (ElevenLabs)", "elevenlabs_key": "ElevenLabs API key", "voice_id": "ElevenLabs Voice ID", "test_voice": "Test voice", "chat": "Chat", "editor": "Content Editor",
        "browser": "Browser", "bug": "Bug Scanner", "analysis": "Product / Competitor Analysis",
        "settings": "Settings & Models", "language": "LANGUAGE", "provider": "AI PROVIDER", "model": "ACTIVE MODEL",
        "home_title": "AI Assistant", "hello": "Hello! How can I help you today?",
        "send": "Send", "clear": "Clear chat", "prompt": "Type a message or give a voice command...",
        "modules": "Quick Actions", "activity": "Recent Activity", "productivity": "Session",
        "browser_action": "Open Browser", "content_action": "Fill Content", "bug_action": "Scan Website",
        "analysis_action": "Analyze Competitors", "task_title": "Give the agent a task",
        "task_hint": "Uses the current browser tab.", "fill": "Fill Content", "scan": "Scan This Site for Bugs",
        "gemini_image": "Gemini image model (Nano Banana)", "keys": "Provider API Keys", "save": "Save Settings",
        "editor_title": "Content Editor", "editor_url": "Admin or content page URL", "editor_task": "What should the agent write?",
        "editor_hint": "The agent searches pages on this site for an accessible content form.", "editor_auto": "Click Save / Submit automatically", "editor_fill": "Generate content and fill form", "browser_open": "Open agent browser",
        "browser_title": "AsurAgent Browser", "go": "Go", "back": "Back", "forward": "Forward", "reload": "Reload",
        "bug_title": "Bug & Error Scanner", "bug_url": "Website URL to scan", "bug_scan": "Scan and report",
        "analysis_title": "Product and Competitor Analysis", "analysis_url": "Your product or website URL", "competitor_urls": "Competitor URLs (one per line)",
        "analysis_request": "Analysis request", "analysis_start": "Start analysis", "settings_title": "Settings and Models",
        "task_default": "Find the appropriate content fields on this page and fill them in Turkish for my task.", "bug_hint": "Scans up to 30 pages on this site.", "plus": "+",
        "gemini_key_label": "Google Gemini API key", "groq_key_label": "Groq API key", "openai_key_label": "OpenAI API key", "claude_key_label": "Anthropic Claude API key",
        "analysis_default": "Compare positioning, audience, strengths, weaknesses, content and UX, then suggest practical opportunities.",
        "task_count": "{count} tasks started",
        "press_to_talk": "Hold to talk", "release_to_send": "Release to send", "logs": "Logs", "clear_logs": "Clear logs",
    },
    "tr": {
        "ready": "Hazır", "responding": "Yanıtlanıyor...", "analyzing": "Analiz ediliyor...", "error": "Hata", "you": "Sen", "chat_cleared": "Sohbet temizlendi.", "listening": "Dinliyorum...", "thinking": "Düşünüyorum...", "speaking": "Konuşuyorum...",
        "listen_on": "Mikrofonu duraklat", "listen_off": "Dinlemeyi başlat", "assistant": "ASUR SESLİ YARDIMCI",
        "voice_key": "Sesli komutlar için Groq API anahtarı gerekir.", "tts_label": "Sesli yanıt (ElevenLabs)", "elevenlabs_key": "ElevenLabs API anahtarı", "voice_id": "ElevenLabs Voice ID", "test_voice": "Sesi dene", "chat": "Sohbet", "editor": "İçerik Editörü",
        "browser": "Tarayıcı", "bug": "Bug Kontrolü", "analysis": "Ürün / Rakip Analizi",
        "settings": "Ayarlar ve Modeller", "language": "DİL", "provider": "AI SAĞLAYICI", "model": "AKTİF MODEL",
        "home_title": "Yapay Zekâ Asistanı", "hello": "Merhaba! Bugün nasıl yardımcı olabilirim?",
        "send": "Gönder", "clear": "Sohbeti temizle", "prompt": "Mesaj yaz veya sesli komut ver...",
        "modules": "Hızlı İşlemler", "activity": "Son Etkinlikler", "productivity": "Oturum",
        "browser_action": "Tarayıcıyı Aç", "content_action": "İçerik Doldur", "bug_action": "Siteyi Tara",
        "analysis_action": "Rakipleri Analiz Et", "task_title": "Ajana görev ver",
        "task_hint": "Açık tarayıcı sekmesi kullanılır.", "fill": "İçeriği Doldur", "scan": "Bu Siteyi Bug Açısından Tara",
        "gemini_image": "Gemini görsel modeli (Nano Banana)", "keys": "Sağlayıcı API Anahtarları", "save": "Ayarları Kaydet",
        "editor_title": "İçerik Editörü", "editor_url": "Admin veya içerik sayfası adresi", "editor_task": "Ajan ne yazsın?",
        "editor_hint": "Ajan, bu sitedeki erişilebilir içerik formlarını arar.", "editor_auto": "Kaydet / Gönder düğmesine otomatik bas", "editor_fill": "İçerik üret ve formu doldur", "browser_open": "Ajan tarayıcısını aç",
        "browser_title": "AsurAgent Tarayıcısı", "go": "Git", "back": "Geri", "forward": "İleri", "reload": "Yenile",
        "bug_title": "Bug ve Hata Kontrolü", "bug_url": "Taranacak site adresi", "bug_scan": "Tara ve raporla",
        "analysis_title": "Ürün ve Rakip Analizi", "analysis_url": "Ürün veya kendi site adresin", "competitor_urls": "Rakip adresleri (her satıra bir adres)",
        "analysis_request": "Analiz isteği", "analysis_start": "Analizi başlat", "settings_title": "Ayarlar ve Modeller",
        "task_default": "Bu sayfadaki uygun içerik alanlarını bul ve görevime göre Türkçe içerik yaz.", "bug_hint": "Bu sitede en fazla 30 sayfa taranır.", "plus": "+",
        "gemini_key_label": "Google Gemini API anahtarı", "groq_key_label": "Groq API anahtarı", "openai_key_label": "OpenAI API anahtarı", "claude_key_label": "Anthropic Claude API anahtarı",
        "analysis_default": "Konumlandırmayı, hedef kitleyi, güçlü ve zayıf yönleri, içerik ve UX'i karşılaştırıp uygulanabilir fırsatlar öner.",
        "task_count": "{count} görev başlatıldı",
        "press_to_talk": "Konuşmak için basılı tut", "release_to_send": "Göndermek için bırak", "logs": "Loglar", "clear_logs": "Logları temizle",
    },
    "de": {
        "ready": "Bereit", "responding": "Antwort wird erstellt...", "analyzing": "Analyse läuft...", "error": "Fehler", "you": "Du", "chat_cleared": "Chat geleert.", "listening": "Ich höre zu...", "thinking": "Ich denke nach...", "speaking": "Ich spreche...",
        "listen_on": "Mikrofon pausieren", "listen_off": "Zuhören starten", "assistant": "ASUR SPRACHASSISTENT",
        "voice_key": "Für Sprachbefehle ist ein Groq-API-Schlüssel erforderlich.", "tts_label": "Sprachausgabe (ElevenLabs)", "elevenlabs_key": "ElevenLabs-API-Schlüssel", "voice_id": "ElevenLabs Voice ID", "test_voice": "Stimme testen", "chat": "Chat", "editor": "Inhaltseditor",
        "browser": "Browser", "bug": "Fehlersuche", "analysis": "Produkt- / Wettbewerbsanalyse",
        "settings": "Einstellungen & Modelle", "language": "SPRACHE", "provider": "KI-ANBIETER", "model": "AKTIVES MODELL",
        "home_title": "KI-Assistent", "hello": "Hallo! Wie kann ich heute helfen?",
        "send": "Senden", "clear": "Chat leeren", "prompt": "Nachricht schreiben oder Sprachbefehl geben...",
        "modules": "Schnellzugriff", "activity": "Letzte Aktivitäten", "productivity": "Sitzung",
        "browser_action": "Browser öffnen", "content_action": "Inhalt ausfüllen", "bug_action": "Website prüfen",
        "analysis_action": "Wettbewerber analysieren", "task_title": "Aufgabe an den Agenten",
        "task_hint": "Der aktuelle Browser-Tab wird verwendet.", "fill": "Inhalt ausfüllen", "scan": "Website auf Fehler prüfen",
        "gemini_image": "Gemini-Bildmodell (Nano Banana)", "keys": "API-Schlüssel der Anbieter", "save": "Einstellungen speichern",
        "editor_title": "Inhaltseditor", "editor_url": "Admin- oder Inhaltsseiten-URL", "editor_task": "Was soll der Agent schreiben?",
        "editor_hint": "Der Agent sucht auf dieser Website nach einem zugänglichen Inhaltsformular.", "editor_auto": "Speichern / Senden automatisch auslösen", "editor_fill": "Inhalt erstellen und Formular ausfüllen", "browser_open": "Agentenbrowser öffnen",
        "browser_title": "AsurAgent Browser", "go": "Öffnen", "back": "Zurück", "forward": "Vorwärts", "reload": "Neu laden",
        "bug_title": "Fehler-Scanner", "bug_url": "Zu prüfende Website-URL", "bug_scan": "Prüfen und Bericht erstellen",
        "analysis_title": "Produkt- und Wettbewerbsanalyse", "analysis_url": "URL Ihres Produkts oder Ihrer Website", "competitor_urls": "Wettbewerber-URLs (eine pro Zeile)",
        "analysis_request": "Analyseauftrag", "analysis_start": "Analyse starten", "settings_title": "Einstellungen und Modelle",
        "task_default": "Finde passende Inhaltsfelder auf dieser Seite und fülle sie passend zu meiner Aufgabe aus.", "bug_hint": "Es werden bis zu 30 Seiten dieser Website geprüft.", "plus": "+",
        "gemini_key_label": "Google-Gemini-API-Schlüssel", "groq_key_label": "Groq-API-Schlüssel", "openai_key_label": "OpenAI-API-Schlüssel", "claude_key_label": "Anthropic-Claude-API-Schlüssel",
        "analysis_default": "Vergleiche Positionierung, Zielgruppe, Stärken, Schwächen, Inhalte und UX und schlage konkrete Chancen vor.",
        "task_count": "{count} Aufgaben gestartet",
        "press_to_talk": "Zum Sprechen halten", "release_to_send": "Zum Senden loslassen", "logs": "Protokolle", "clear_logs": "Protokolle leeren",
    },
}


class AsurAgentApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Asur Agent — Cloud & Local AI Web Assistant")
        self.geometry("1160x730")
        self.minsize(780, 520)
        self.configure(fg_color=BG_MAIN)

        self.config = self._load_config()
        self.language = self.config.get("language", "en") if self.config.get("language", "en") in APP_TEXT else "en"
        if self.config.get("provider") == "Ollama (Yerel)":
            self.config["provider"] = "Ollama (Local)"
        legacy_voice_id = self.config.pop("elevenlabs_voice_id", "").strip()
        if legacy_voice_id and not self.config.get(f"elevenlabs_voice_id_{self.language}"):
            self.config[f"elevenlabs_voice_id_{self.language}"] = legacy_voice_id
        self.provider_var = ctk.StringVar(value=self.config.get("provider", "Gemini"))
        self.chat_history = []
        self.is_running = False
        self.browser_view = None
        self.browser_responses = {}
        self.browser_url = "https://www.google.com"
        self.browser_scan_events = []
        self.browser_action_lock = threading.Lock()
        self.browser_tabs = [{"id": uuid.uuid4().hex, "url": "https://www.google.com", "title": "Google"}]
        self.active_browser_tab = self.browser_tabs[0]["id"]
        self.voice_state = "idle"
        self.voice_recording = False
        self.voice_stop_event = None
        self.voice_chunks = []
        self.voice_level = 0.0
        self.voice_thread = None
        self.elevenlabs_quota_blocked = False
        self.session_tasks = 0
        self.session_started = time.monotonic()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main_area()
        self.switch_page("chat")

    def tr(self, key):
        return APP_TEXT.get(self.language, APP_TEXT["en"]).get(key, APP_TEXT["en"].get(key, key))

    def language_name(self):
        return {"en": "English", "de": "German", "tr": "Turkish"}.get(self.language, "English")

    def _translated(self, widget, key):
        widget._asur_translation_key = key
        widget.configure(text=self.tr(key))
        return widget

    def _apply_language(self, language):
        self.language = language if language in APP_TEXT else "en"
        self.config["language"] = self.language
        self._localize_tree(self)
        self.chat_entry.configure(placeholder_text=self.tr("prompt"))
        self.status_dot.configure(text="● " + self.tr("ready"))
        self.provider_label.configure(text=self.tr("provider"))
        self.model_label.configure(text=self.tr("model"))
        self.voice_key_hint.configure(text=self.tr("voice_key"))
        self.logs_nav_button.configure(text=self.tr("logs"))
        if hasattr(self, "speech_engine_label"):
            self.speech_engine_label.configure(text={"en": "Speech engine", "de": "Sprachausgabe", "tr": "Ses motoru"}.get(self.language, "Speech engine"))
        if hasattr(self, "clear_logs_button"):
            self.clear_logs_button.configure(text=self.tr("clear_logs"))
        if hasattr(self, "session_summary"):
            self.session_summary.configure(text=self._session_summary_text())
        self._refresh_voice_ui()

    def _localize_tree(self, parent):
        known = {}
        for locale in APP_TEXT.values():
            for key, value in locale.items():
                known[value] = key
        for child in parent.winfo_children():
            key = getattr(child, "_asur_translation_key", None)
            if not key:
                try:
                    key = known.get(child.cget("text"))
                except Exception:
                    key = None
            if key:
                child.configure(text=self.tr(key))
            if child.winfo_children():
                self._localize_tree(child)

    def _draw_brand_mark(self, canvas):
        canvas.delete("all")
        canvas.create_oval(2, 2, 42, 42, fill="#0969da", outline="#50a7ff", width=1)
        canvas.create_rectangle(11, 13, 33, 32, fill="#d7ecff", outline="#91cbff", width=1)
        canvas.create_arc(15, 7, 29, 20, start=0, extent=180, style="arc", outline="#d7ecff", width=2)
        canvas.create_oval(16, 20, 20, 24, fill="#0878ff", outline="")
        canvas.create_oval(24, 20, 28, 24, fill="#0878ff", outline="")
        canvas.create_line(18, 28, 26, 28, fill="#0878ff", width=2)

    def _load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "provider": "Gemini",
            "model": "gemini-helium",
            "gemini_key": "",
            "groq_key": "",
        }

    def _save_config(self):
        self.config["provider"] = self.provider_var.get()
        self.config["model"] = self.model_var.get()
        self.config["language"] = self.language
        self.config["gemini_key"] = self.gemini_key_entry.get().strip()
        self.config["groq_key"] = self.groq_key_entry.get().strip()
        self.config["openai_key"] = self.openai_key_entry.get().strip()
        self.config["anthropic_key"] = self.anthropic_key_entry.get().strip()
        self.config["gemini_image_model"] = self.gemini_image_model.get().strip()
        self.config["elevenlabs_key"] = self.elevenlabs_key_entry.get().strip()
        self.config["speech_engine"] = self.speech_engine_var.get()
        for lang in ("en", "de", "tr"):
            self.config[f"elevenlabs_voice_id_{lang}"] = self.elevenlabs_voice_entries[lang].get().strip()
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2)
        self.log("Settings and API keys saved.")

    # ---------------------------------------------------------
    # ORTAK YAPAY ZEKA ÇAĞRISI (Gemini / Groq / Ollama)
    # ---------------------------------------------------------
    def _test_speech_output(self):
        self.config["elevenlabs_key"] = self.elevenlabs_key_entry.get().strip()
        self.config["speech_engine"] = self.speech_engine_var.get()
        for lang in ("en", "de", "tr"):
            self.config[f"elevenlabs_voice_id_{lang}"] = self.elevenlabs_voice_entries[lang].get().strip()
        self._speak_in_browser(self._speech_message("test"))

    def call_ai(self, messages):
        provider = self.provider_var.get()
        model = self.model_var.get().strip()

        if provider == "Gemini":
            api_key = self.config.get("gemini_key", "").strip()
            if not api_key:
                raise ValueError("Gemini API key is missing. Add it in Settings.")
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            contents = []
            for m in messages:
                role = "user" if m["role"] == "user" else "model"
                contents.append({"role": role, "parts": [{"text": m["content"]}]})
            r = requests.post(url, json={"contents": contents}, timeout=60)
            if r.status_code != 200:
                raise RuntimeError(f"Gemini API error ({r.status_code}): {r.text[:250]}")
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]

        elif provider == "Claude":
            api_key = self.config.get("anthropic_key", "").strip()
            if not api_key:
                raise ValueError("Add an Anthropic API key in Settings & Models.")
            system_text = "\n".join(item["content"] for item in messages if item.get("role") == "system")
            claude_messages = [item for item in messages if item.get("role") != "system"]
            payload = {"model": model, "max_tokens": 4096, "messages": claude_messages}
            if system_text:
                payload["system"] = system_text
            r = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers={"x-api-key": api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                json=payload,
                timeout=90,
            )
            if r.status_code != 200:
                raise RuntimeError(f"Claude API error ({r.status_code}): {r.text[:250]}")
            parts = r.json().get("content", [])
            return "\n".join(part.get("text", "") for part in parts if part.get("type") == "text")

        elif provider == "OpenAI":
            api_key = self.config.get("openai_key", "").strip()
            if not api_key:
                raise ValueError("Add an OpenAI API key in Settings & Models.")
            r = requests.post(
                "https://api.openai.com/v1/responses",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={"model": model, "input": messages},
                timeout=90,
            )
            if r.status_code != 200:
                raise RuntimeError(f"OpenAI API error ({r.status_code}): {r.text[:250]}")
            parts = [part.get("text", "") for item in r.json().get("output", []) for part in item.get("content", []) if part.get("type") == "output_text"]
            return "\n".join(parts).strip()

        elif provider == "Groq":
            api_key = self.config.get("groq_key", "").strip()
            if not api_key:
                raise ValueError("Groq API key is missing. Add it in Settings.")
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }
            payload = {"model": model, "messages": messages, "temperature": 0.4}
            r = requests.post(url, headers=headers, json=payload, timeout=60)
            if r.status_code != 200:
                raise RuntimeError(f"Groq API error ({r.status_code}): {r.text[:250]}")
            return r.json()["choices"][0]["message"]["content"]

        else:
            res = ollama.chat(model=model, messages=messages)
            return res["message"]["content"]

    # ---------------------------------------------------------
    # SOL SIDEBAR
    # ---------------------------------------------------------
    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=BG_SIDEBAR)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.logs_nav_button = ctk.CTkButton(
            self.sidebar, text=self.tr("logs"), anchor="w", height=38, corner_radius=8,
            font=("Segoe UI", 12, "bold"), fg_color="transparent", hover_color=BG_CARD,
            text_color=TEXT_MUTED, command=lambda: self.switch_page("logs"),
        )
        self.logs_nav_button.pack(side="bottom", fill="x", padx=14, pady=(3, 7))

        self.voice_card = ctk.CTkFrame(self.sidebar, fg_color=BG_CARD, corner_radius=10)
        self.voice_card.pack(side="bottom", fill="x", padx=12, pady=(0, 7))
        ctk.CTkLabel(self.voice_card, text=self.tr("assistant"), font=("Segoe UI", 10, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=10, pady=(7, 0))
        self.voice_state_label = ctk.CTkLabel(self.voice_card, text=self.tr("ready"), font=("Segoe UI", 10), text_color=TEXT_MUTED)
        self.voice_state_label.pack(anchor="w", padx=10, pady=(0, 1))
        self.voice_key_hint = ctk.CTkLabel(self.voice_card, text=self.tr("voice_key"), font=("Segoe UI", 9), text_color=TEXT_MUTED)
        self.voice_key_hint.pack(anchor="w", padx=10, pady=(0, 1))
        self.voice_canvas = tk.Canvas(self.voice_card, width=210, height=36, bg=BG_CARD, highlightthickness=0)
        self.voice_canvas.pack(fill="x", padx=7, pady=(0, 2))
        self.voice_button = ctk.CTkButton(self.voice_card, text=self.tr("press_to_talk"), height=32, fg_color=ACCENT, hover_color=ACCENT_HOVER, command=lambda: None)
        self.voice_button.pack(fill="x", padx=9, pady=(0, 7))
        self.voice_button.bind("<ButtonPress-1>", self.begin_voice_capture, add="+")
        self.voice_button.bind("<ButtonRelease-1>", self.end_voice_capture, add="+")
        self.voice_button.bind("<KeyPress-space>", self.begin_voice_capture, add="+")
        self.voice_button.bind("<KeyRelease-space>", self.end_voice_capture, add="+")
        self.after(100, self._animate_voice_assistant)

        self.status_frame = ctk.CTkFrame(self.sidebar, fg_color=BG_CARD, corner_radius=10)
        self.status_frame.pack(side="bottom", fill="x", padx=12, pady=(0, 7))
        self.status_dot = ctk.CTkLabel(self.status_frame, text="● " + self.tr("ready"), font=("Segoe UI", 11, "bold"), text_color=SUCCESS)
        self.status_dot.pack(anchor="w", padx=11, pady=(6, 1))
        self.status_sub = ctk.CTkLabel(self.status_frame, text=f"{self.provider_var.get()} • Cloud", font=("Segoe UI", 9), text_color=TEXT_MUTED)
        self.status_sub.pack(anchor="w", padx=11, pady=(0, 6))

        self.sidebar_content = ctk.CTkScrollableFrame(self.sidebar, fg_color="transparent", corner_radius=0, scrollbar_button_color="#344154")
        self.sidebar_content.pack(fill="both", expand=True)

        brand = ctk.CTkFrame(self.sidebar_content, fg_color="transparent")
        brand.pack(fill="x", padx=15, pady=(12, 8))
        mark = tk.Canvas(brand, width=42, height=42, bg=BG_SIDEBAR, highlightthickness=0)
        mark.pack(side="left", padx=(0, 8))
        self._draw_brand_mark(mark)
        ctk.CTkLabel(brand, text="ASUR AGENT", font=("Segoe UI", 17, "bold"), text_color=TEXT_PRIMARY).pack(side="left")

        self.nav_buttons = {}
        menus = [("chat", "chat"), ("editor", "editor"), ("browser", "browser"), ("bug", "bug"), ("analysis", "analysis"), ("settings", "settings")]
        for key, label_key in menus:
            button = ctk.CTkButton(
                self.sidebar_content, text=self.tr(label_key), anchor="w", height=39,
                corner_radius=8, font=("Segoe UI", 12, "bold"), fg_color="transparent",
                hover_color=BG_CARD, text_color=TEXT_MUTED, command=lambda page=key: self.switch_page(page),
            )
            button.pack(fill="x", padx=10, pady=2)
            button._asur_translation_key = label_key
            self.nav_buttons[key] = button

        ctk.CTkFrame(self.sidebar_content, height=1, fg_color="#2a3140").pack(fill="x", padx=14, pady=9)
        ctk.CTkLabel(self.sidebar_content, text=self.tr("language"), font=("Segoe UI", 9, "bold"), text_color=TEXT_MUTED).pack(anchor="w", padx=16, pady=(0, 3))
        self.language_var = ctk.StringVar(value=self.language)
        self.language_menu = ctk.CTkOptionMenu(self.sidebar_content, values=["en", "de", "tr"], variable=self.language_var, fg_color=BG_INPUT, button_color=ACCENT, command=self._apply_language, height=30)
        self.language_menu.pack(fill="x", padx=12, pady=(0, 8))

        self.provider_label = ctk.CTkLabel(self.sidebar_content, text=self.tr("provider"), font=("Segoe UI", 9, "bold"), text_color=TEXT_MUTED)
        self.provider_label.pack(anchor="w", padx=16, pady=(0, 3))
        self.provider_var = ctk.StringVar(value=self.config.get("provider", "Gemini"))
        self.provider_menu = ctk.CTkOptionMenu(self.sidebar_content, values=list(PROVIDER_MODELS.keys()), variable=self.provider_var, fg_color=BG_INPUT, button_color=ACCENT, command=self._on_provider_change, height=30)
        self.provider_menu.pack(fill="x", padx=12, pady=(0, 8))

        self.model_label = ctk.CTkLabel(self.sidebar_content, text=self.tr("model"), font=("Segoe UI", 9, "bold"), text_color=TEXT_MUTED)
        self.model_label.pack(anchor="w", padx=16, pady=(0, 3))
        initial_models = PROVIDER_MODELS.get(self.provider_var.get(), ["gemini-2.5-flash"])
        self.model_var = ctk.StringVar(value=self.config.get("model", initial_models[0]))
        if self.model_var.get() not in initial_models:
            self.model_var.set(initial_models[0])
        self.model_menu = ctk.CTkComboBox(self.sidebar_content, values=initial_models, variable=self.model_var, fg_color=BG_INPUT, border_color="#2e3646", height=30)
        self.model_menu.pack(fill="x", padx=12, pady=(0, 12))

    def _on_provider_change(self, choice):
        models = PROVIDER_MODELS.get(choice, [])
        self.model_menu.configure(values=models)
        if models:
            self.model_var.set(models[0])
        mode_text = "Local mode" if "Ollama" in choice else "Cloud mode"
        self.status_sub.configure(text=f"{choice} • {mode_text}")
        self.log(f"Provider changed: {choice} ({self.model_var.get()})")

    # ---------------------------------------------------------
    # ANA İÇERİK & LOG
    # ---------------------------------------------------------
    def _build_main_area(self):
        self.main_wrapper = ctk.CTkFrame(self, fg_color=BG_MAIN, corner_radius=0)
        self.main_wrapper.grid(row=0, column=1, sticky="nsew")
        self.main_wrapper.grid_rowconfigure(0, weight=1)
        self.main_wrapper.grid_rowconfigure(1, weight=0)
        self.main_wrapper.grid_columnconfigure(0, weight=1)

        self.page_container = ctk.CTkFrame(
            self.main_wrapper, fg_color=BG_MAIN, corner_radius=0
        )
        self.page_container.grid(row=0, column=0, sticky="nsew", padx=12, pady=(10, 8))
        self.page_container.grid_rowconfigure(0, weight=1)
        self.page_container.grid_columnconfigure(0, weight=1)

        self.pages = {
            "chat": self._build_chat_page(),
            "editor": self._build_editor_page(),
            "browser": self._build_browser_page(),
            "bug": self._build_bug_page(),
            "analysis": self._build_analysis_page(),
            "settings": self._build_settings_page(),
            "logs": ctk.CTkFrame(self.page_container, fg_color="transparent"),
        }

        log_card = ctk.CTkFrame(
            self.pages["logs"], fg_color=BG_SIDEBAR, corner_radius=10
        )
        log_card.pack(fill="both", expand=True)

        log_header = ctk.CTkFrame(log_card, fg_color="transparent")
        log_header.pack(fill="x", padx=12, pady=(8, 2))
        ctk.CTkLabel(
            log_header,
            text=">_ System & Agent Logs",
            font=("Consolas", 11, "bold"),
            text_color=TEXT_MUTED,
        ).pack(side="left")

        ctk.CTkButton(
            log_header,
            text=self.tr("clear_logs"),
            width=64,
            height=22,
            font=("Segoe UI", 10),
            fg_color=BG_CARD,
            hover_color="#2a3140",
            command=lambda: self.log_box.delete("1.0", "end"),
        )
        self.clear_logs_button = log_header.winfo_children()[-1]
        self.clear_logs_button.configure(text=self.tr("clear_logs"))
        self.clear_logs_button.pack(side="right")

        self.log_box = ctk.CTkTextbox(
            log_card,
            fg_color="#0b0d12",
            text_color="#cbd5e1",
            font=("Consolas", 11),
            corner_radius=6,
        )
        self.log_box.pack(fill="both", expand=True, padx=10, pady=(2, 10))
        self.log("Asur Agent started. Add a provider API key in Settings if needed.")

    # ---------------------------------------------------------
    # SAYFA 1: SOHBET
    # ---------------------------------------------------------
    def _build_chat_page(self):
        frame = ctk.CTkFrame(self.page_container, fg_color="transparent")
        frame.grid_columnconfigure(0, weight=7)
        frame.grid_columnconfigure(1, weight=4)
        frame.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        title = ctk.CTkLabel(header, text=self.tr("home_title"), font=("Segoe UI", 22, "bold"), text_color=TEXT_PRIMARY)
        title.pack(side="left")
        title._asur_translation_key = "home_title"
        ctk.CTkButton(header, text=self.tr("clear"), width=110, height=30, fg_color=BG_CARD, hover_color="#2a3140", command=self.clear_chat).pack(side="right")

        center = ctk.CTkFrame(frame, fg_color="transparent")
        center.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        center.grid_columnconfigure(0, weight=1)
        center.grid_rowconfigure(1, weight=1)

        hero = ctk.CTkFrame(center, fg_color=BG_SIDEBAR, corner_radius=14, height=140)
        hero.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        hero.grid_propagate(False)
        self.hero_logo = tk.Canvas(hero, width=124, height=124, bg=BG_SIDEBAR, highlightthickness=0)
        self.hero_logo.pack(side="right", padx=22, pady=8)
        self._draw_brand_mark(self.hero_logo)
        self.hero_logo.scale("all", 22, 22, 2.6, 2.6)
        welcome = ctk.CTkLabel(hero, text=self.tr("hello"), font=("Segoe UI", 20, "bold"), text_color=TEXT_PRIMARY, justify="left", wraplength=460)
        welcome.pack(side="left", padx=24, pady=28)
        welcome._asur_translation_key = "hello"

        self.chat_scroll = ctk.CTkScrollableFrame(center, fg_color=BG_SIDEBAR, corner_radius=12)
        self.chat_scroll.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        self._add_chat_bubble("Asur Agent", self.tr("hello"), is_user=False)

        input_bar = ctk.CTkFrame(center, fg_color=BG_CARD, corner_radius=12)
        input_bar.grid(row=2, column=0, sticky="ew")
        input_bar.grid_columnconfigure(0, weight=1)
        self.chat_entry = ctk.CTkEntry(input_bar, placeholder_text=self.tr("prompt"), height=44, fg_color="transparent", border_width=0, font=("Segoe UI", 13))
        self.chat_entry.grid(row=0, column=0, sticky="ew", padx=(14, 8), pady=6)
        self.chat_entry.bind("<Return>", lambda e: self.send_chat())
        self.chat_send_btn = ctk.CTkButton(input_bar, text=self.tr("send"), width=96, height=36, corner_radius=8, fg_color=ACCENT, hover_color=ACCENT_HOVER, font=("Segoe UI", 12, "bold"), command=self.send_chat)
        self.chat_send_btn.grid(row=0, column=1, padx=(0, 8), pady=6)

        right = ctk.CTkFrame(frame, fg_color="transparent", width=210)
        right.grid(row=1, column=1, sticky="nsew")
        right.grid_propagate(False)
        quick = ctk.CTkFrame(right, fg_color=BG_SIDEBAR, corner_radius=12)
        quick.pack(fill="x", pady=(0, 10))
        qtitle = ctk.CTkLabel(quick, text=self.tr("modules"), font=("Segoe UI", 13, "bold"), text_color=TEXT_PRIMARY)
        qtitle.pack(anchor="w", padx=14, pady=(12, 7))
        qtitle._asur_translation_key = "modules"
        for key, command in [("browser_action", lambda: self.switch_page("browser")), ("content_action", lambda: self.switch_page("editor")), ("bug_action", lambda: self.switch_page("bug")), ("analysis_action", lambda: self.switch_page("analysis"))]:
            button = ctk.CTkButton(quick, text=self.tr(key), height=34, anchor="w", fg_color=BG_CARD, hover_color="#2a3140", command=command)
            button.pack(fill="x", padx=10, pady=3)
            button._asur_translation_key = key
        ctk.CTkFrame(quick, height=5, fg_color="transparent").pack()

        activity = ctk.CTkFrame(right, fg_color=BG_SIDEBAR, corner_radius=12)
        activity.pack(fill="both", expand=True, pady=(0, 10))
        atitle = ctk.CTkLabel(activity, text=self.tr("activity"), font=("Segoe UI", 13, "bold"), text_color=TEXT_PRIMARY)
        atitle.pack(anchor="w", padx=14, pady=(12, 6))
        atitle._asur_translation_key = "activity"
        self.activity_box = ctk.CTkTextbox(activity, fg_color=BG_CARD, border_width=0, font=("Segoe UI", 10), wrap="word")
        self.activity_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.activity_box.insert("1.0", self.tr("ready"))
        self.activity_box.configure(state="disabled")

        session = ctk.CTkFrame(right, fg_color=BG_SIDEBAR, corner_radius=12)
        session.pack(fill="x")
        stitle = ctk.CTkLabel(session, text=self.tr("productivity"), font=("Segoe UI", 13, "bold"), text_color=TEXT_PRIMARY)
        stitle.pack(anchor="w", padx=14, pady=(10, 2))
        stitle._asur_translation_key = "productivity"
        self.session_summary = ctk.CTkLabel(session, text=self._session_summary_text(), font=("Segoe UI", 11), text_color=TEXT_MUTED)
        self.session_summary.pack(anchor="w", padx=14, pady=(0, 10))
        return frame

    def _add_chat_bubble(self, sender, text, is_user=False):
        outer = ctk.CTkFrame(self.chat_scroll, fg_color="transparent")
        outer.pack(fill="x", padx=12, pady=6)

        bubble = ctk.CTkFrame(
            outer, fg_color=ACCENT if is_user else BG_CARD, corner_radius=12
        )
        bubble.pack(anchor="e" if is_user else "w", ipadx=6, ipady=4)

        ctk.CTkLabel(
            bubble,
            text=sender,
            font=("Segoe UI", 10, "bold"),
            text_color="#dbeafe" if is_user else TEXT_MUTED,
        ).pack(anchor="w", padx=12, pady=(6, 0))

        ctk.CTkLabel(
            bubble,
            text=text,
            font=("Segoe UI", 13),
            text_color=TEXT_PRIMARY,
            wraplength=600,
            justify="left",
        ).pack(anchor="w", padx=12, pady=(2, 8))

        self.after(50, lambda: self.chat_scroll._parent_canvas.yview_moveto(1.0))

    def _record_activity(self, label):
        self.session_tasks += 1
        if hasattr(self, "session_summary"):
            self.session_summary.configure(text=self._session_summary_text())
        if hasattr(self, "activity_box"):
            stamp = datetime.datetime.now().strftime("%H:%M")
            self.activity_box.configure(state="normal")
            self.activity_box.insert("1.0", f"{stamp}  {label}\n")
            self.activity_box.configure(state="disabled")

    def _session_summary_text(self):
        return self.tr("task_count").format(count=self.session_tasks)

    def clear_chat(self):
        self.chat_history.clear()
        for w in self.chat_scroll.winfo_children():
            w.destroy()
        self._add_chat_bubble("Asur Agent", self.tr("chat_cleared"), is_user=False)

    def send_chat(self):
        msg = self.chat_entry.get().strip()
        if not msg or self.is_running:
            return
        self.chat_entry.delete(0, "end")
        self._add_chat_bubble(self.tr("you"), msg, is_user=True)
        self.chat_history.append({"role": "user", "content": msg})
        self._record_activity("Chat request")
        if self._dispatch_agent_command(msg, source="text"):
            return
        self._set_status(f"● {self.tr('responding')}", WARNING)
        self.chat_send_btn.configure(state="disabled")
        threading.Thread(target=self._run_chat, daemon=True).start()

    def _run_chat(self):
        try:
            self.log(f"Chat request ({self.provider_var.get()} / {self.model_var.get()})...")
            messages = [{"role": "system", "content": f"Reply in {self.language_name()} unless the user asks for another language."}] + list(self.chat_history)
            reply = self.call_ai(messages)
            self.chat_history.append({"role": "assistant", "content": reply})
            self.after(0, lambda: self._add_chat_bubble("Asur Agent", reply, is_user=False))
            self.log("Chat response received.")
        except Exception as e:
            self.log(f"[!] Error: {e}")
            self.after(0, lambda: self._add_chat_bubble("System", f"{self.tr('error')}: {e}", is_user=False))
        finally:
            self.after(0, lambda: self.chat_send_btn.configure(state="normal"))
            self.after(0, lambda: self._set_status(f"● {self.tr('ready')}", SUCCESS))

    # ---------------------------------------------------------
    # SAYFA 2: İÇERİK EDİTÖRÜ
    # ---------------------------------------------------------
    def _dispatch_agent_command(self, text, source="text"):
        normalized = self._normalize_voice_text(text)
        url_match = re.search(r"https?://[^\s<>]+", text, re.IGNORECASE)
        site_map = {"youtube": "https://www.youtube.com", "google": "https://www.google.com", "gmail": "https://mail.google.com"}
        navigation_request = any(word in normalized for word in ("open", "launch", "go to", "visit", "aufmachen", "offne")) or bool(re.search(r"\b(ac|git|gir|baslat)\b", normalized))
        target_url = url_match.group(0).rstrip(".,!?;)") if url_match else None
        if not target_url and navigation_request:
            target_url = next((url for name, url in site_map.items() if name in normalized), None)
        if target_url and (navigation_request or any(name in normalized for name in site_map)):
            self.switch_page("browser")
            self.open_browser_url(target_url)
            message = f"Opening {target_url} in the AsurAgent browser."
            self._add_chat_bubble("Asur Agent", message, is_user=False)
            self._speak_in_browser(message)
            return True

        translation = any(word in normalized for word in ("translate", "translation", "cevir", "ingilizce", "english", "englisch", "uberset", "uebersetz"))
        broad_scope = any(word in normalized for word in ("all content", "all contents", "everything", "entire site", "butun icerik", "tum icerik", "sistemdeki", "alle inhalte", "gesamte seite"))
        content_scope = any(word in normalized for word in ("content", "icerik", "inhalt"))
        if translation and (broad_scope or content_scope):
            if not self.browser_view:
                self.switch_page("browser")
                message = "Open the admin page in the AsurAgent browser first, then repeat the translation request."
                self._add_chat_bubble("Asur Agent", message, is_user=False)
                self._speak_in_browser(message)
                return True
            self.start_browser_agent_task(text)
            return True
        return False

    def start_browser_agent_task(self, task):
        current_url = self.browser_url_entry.get().strip() or self.browser_url
        if not current_url or not self.browser_view:
            self._add_chat_bubble("Asur Agent", "Open the target page in the in-app browser first.", is_user=False)
            return
        self.switch_page("browser")
        self.browser_task.delete("1.0", "end")
        self.browser_task.insert("1.0", task)
        self._record_activity("Browser task started")
        self._set_status("Agent is working in the browser...", WARNING)
        self._add_chat_bubble("Asur Agent", "I’m inspecting the admin page and will work through its visible controls in the browser.", is_user=False)
        threading.Thread(target=self._run_browser_agent_task, args=(task, current_url), daemon=True).start()

    def _run_browser_agent_task(self, task, start_url):
        visited, completed_actions = [], 0
        try:
            with self.browser_action_lock:
                current_url = start_url
                first_snapshot = True
                can_save = False
                save_field_selector = None
                for _step in range(100):
                    if first_snapshot:
                        snapshot = self._navigate_embedded(current_url)
                        first_snapshot = False
                    else:
                        snapshot = self._webview_request("snapshot", timeout=20)
                    current_url = snapshot.get("url") or current_url
                    if current_url not in visited:
                        visited.append(current_url)
                    if len(visited) > 40:
                        raise RuntimeError("Stopped after reaching the 40-page safety limit.")
                    prompt = f"""
You control the visible page in the user's in-app browser to complete this authorized task.
Task: {task}
Current page snapshot: {json.dumps(snapshot, ensure_ascii=False)[:16000]}
Pages already visited: {json.dumps(visited[-40:], ensure_ascii=False)}
Previous action count: {completed_actions}

Choose exactly one next action and return only JSON:
{{"action":"click","selector":"..."}}
{{"action":"navigate","url":"..."}}
{{"action":"fill","values":{{"exact-selector":"translated value"}}}}
{{"action":"submit"}}
{{"action":"done","summary":"..."}}

Rules:
- Use only controls and fields present in this snapshot. Keep navigation on the current site.
- For translation, translate existing user-authored content fields to the requested language. Preserve meaning. Do not translate passwords, IDs, URLs, code, or settings.
- Work through existing content records and pagination when visible. Do not choose add/create actions.
- Never delete, publish, unpublish, change account/settings, or follow logout links.
- After filling a content edit form, submit through its normal save/update control, then continue with remaining records.
- If no safe relevant control is available, return done and say what was reached. Do not claim all content is translated unless all visible records were processed.
"""
                    raw = self.call_ai([{"role": "user", "content": prompt}])
                    match = re.search(r"\{.*\}", raw, re.DOTALL)
                    if not match:
                        raise ValueError("The model did not return a browser action in JSON.")
                    action = json.loads(match.group(0))
                    kind = action.get("action", "").lower()
                    if kind == "done":
                        summary = action.get("summary", "Browser task finished.")
                        self.log(f"Browser agent finished after {completed_actions} actions across {len(visited)} pages.")
                        self.log(f"Agent summary: {summary}")
                        self.after(0, lambda result=summary: self._add_chat_bubble("Asur Agent", result, is_user=False))
                        return
                    if kind == "navigate":
                        target = self._clean_link(current_url, action.get("url", ""))
                        if not target or not self._same_site(target, start_url):
                            raise ValueError("Blocked navigation outside the current site.")
                        current_url = target
                        self.browser_view.dispatch(lambda destination=target: self.browser_view.navigate(destination))
                    elif kind == "click":
                        selector = action.get("selector", "")
                        control = next((item for item in snapshot.get("controls", []) if item.get("selector") == selector), None)
                        if not control:
                            raise ValueError("Requested control was not in the visible page snapshot.")
                        control_text = self._normalize_voice_text(control.get("text", "") + " " + control.get("href", ""))
                        if re.search(r"delete|remove|trash|publish|unpublish|logout|sign.?out|settings|account|profile|password|create|add new|new post|neuer|hinzufugen|ekle|olustur|sil|yayinla|cikis|ausloggen|veroffentlichen", control_text):
                            raise ValueError("Blocked a destructive or account-level control.")
                        if re.search(r"save|update|kaydet|guncelle|speichern", control_text):
                            if not can_save:
                                raise ValueError("Blocked a save control before the agent filled content.")
                            result = self._webview_request("submit", {"fieldSelector": save_field_selector})
                            if not result.get("submitted"):
                                raise RuntimeError("No safe save/update button was found in the form.")
                            can_save = False
                            completed_actions += 1
                            time.sleep(0.8)
                            continue
                        href = control.get("href")
                        if href and (not self._clean_link(current_url, href) or not self._same_site(href, start_url)):
                            raise ValueError("Blocked a link outside the current site.")
                        result = self._webview_request("click", {"selector": selector})
                        if not result.get("clicked"):
                            raise RuntimeError(result.get("error", "Click failed."))
                    elif kind == "fill":
                        values = action.get("values", {})
                        valid_selectors = {field.get("selector") for field in snapshot.get("fields", [])}
                        if not values or any(selector not in valid_selectors for selector in values):
                            raise ValueError("Requested field was not in the page snapshot.")
                        result = self._webview_request("fill", values)
                        can_save = bool(result.get("filled", 0))
                        save_field_selector = next(iter(values), None)
                        self.log(f"Browser agent filled {result.get('filled', 0)} fields on {current_url}.")
                    elif kind == "submit":
                        if not can_save:
                            raise ValueError("Blocked save because the agent has not filled content on this page.")
                        result = self._webview_request("submit", {"fieldSelector": save_field_selector})
                        if not result.get("submitted"):
                            raise RuntimeError("No safe save/update button was found in the form.")
                        can_save = False
                        save_field_selector = None
                    else:
                        raise ValueError(f"Unsupported browser action: {kind}")
                    completed_actions += 1
                    time.sleep(0.8)
                raise RuntimeError("Stopped after the 100-action safety limit.")
        except Exception as error:
            self.log(f"[!] Browser agent stopped: {error}")
            self.after(0, lambda message=str(error): self._add_chat_bubble("Asur Agent", f"Browser task stopped: {message}", is_user=False))
        finally:
            self.after(0, lambda: self._set_status(self.tr("ready"), SUCCESS))

    def _build_editor_page(self):
        frame = ctk.CTkFrame(self.page_container, fg_color="transparent")
        ctk.CTkLabel(
            frame, text=self.tr("editor_title"), font=("Segoe UI", 22, "bold"), text_color=TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 12))

        card = ctk.CTkScrollableFrame(frame, fg_color=BG_SIDEBAR, corner_radius=12, height=360)
        card.pack(fill="both", expand=True)

        ctk.CTkLabel(
            card, text=self.tr("editor_url"), font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=18, pady=(16, 4))
        self.editor_url = ctk.CTkEntry(
            card,
            placeholder_text="https://example.com/admin/content",
            height=38,
            fg_color=BG_INPUT,
            border_color="#2e3646",
        )
        self.editor_url.pack(fill="x", padx=18)
        editor_hint = ctk.CTkLabel(card, text=self.tr("editor_hint"), font=("Segoe UI", 10), text_color=TEXT_MUTED, wraplength=780, justify="left")
        editor_hint.pack(anchor="w", padx=18, pady=(4, 0))

        ctk.CTkLabel(
            card, text=self.tr("editor_task"), font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=18, pady=(14, 4))
        self.editor_task = ctk.CTkTextbox(
            card, height=100, fg_color=BG_INPUT, border_color="#2e3646", border_width=1
        )
        self.editor_task.pack(fill="x", padx=18)
        self.editor_task.delete("1.0", "end")
        self.editor_task.insert("1.0", self.tr("task_default"))
        opts = ctk.CTkFrame(card, fg_color="transparent")
        opts.pack(fill="x", padx=18, pady=12)

        self.auto_submit_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            opts, text=self.tr("editor_auto"), variable=self.auto_submit_var
        ).pack(side="left", padx=(0, 20))


        action_row = ctk.CTkFrame(frame, fg_color="transparent")
        action_row.pack(fill="x", pady=(8, 12))
        self.editor_btn = ctk.CTkButton(
            action_row,
            text=self.tr("editor_fill"),
            height=42,
            corner_radius=8,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            font=("Segoe UI", 13, "bold"),
            command=self.start_editor,
        )
        self.editor_btn.pack(side="left", padx=(0, 10))
        self.browser_preview_btn = ctk.CTkButton(
            action_row,
            text=self.tr("browser_open"),
            height=42,
            corner_radius=8,
            fg_color=BG_CARD,
            hover_color="#2a3140",
            command=self.start_browser_preview,
        )
        self.browser_preview_btn.pack(side="left")

        return frame

    def start_browser_preview(self):
        url = self.editor_url.get().strip() or "https://www.google.com"
        self.browser_url_entry.delete(0, "end")
        self.browser_url_entry.insert(0, url)
        self.switch_page("browser")
        self.open_browser_url(url)

    def start_editor(self, url=None, task=None):
        url = (url or self.editor_url.get()).strip()
        task = task if task is not None else self.editor_task.get("1.0", "end").strip()
        if not url:
            self.log("[!] Enter the page URL to fill.")
            return
        if self.browser_view is None:
            self.switch_page("browser")
        if not self.browser_view:
            return
        self._record_activity("Content task started")
        self.editor_btn.configure(state="disabled")
        self._set_status("Filling content...", WARNING)
        if url != self.browser_url:
            self.open_browser_url(url)
        self.switch_page("browser")
        threading.Thread(target=self._run_editor, args=(url, task), daemon=True).start()

    def _navigate_embedded(self, url):
        if not self.browser_view:
            raise RuntimeError("Embedded browser is not available.")
        done = threading.Event()
        self.browser_view.dispatch(lambda: (self.browser_view.navigate(url), done.set()))
        done.wait(5)
        deadline = time.time() + 4
        target = urlparse(url)
        while time.time() < deadline:
            active = urlparse(self.browser_url)
            if active.netloc.lower() == target.netloc.lower() and active.path.rstrip("/") == target.path.rstrip("/"):
                break
            time.sleep(0.1)
        time.sleep(1.0)
        return self._webview_request("snapshot", timeout=15)

    def _discover_embedded_form(self, start_url, max_pages=30):
        start = self._clean_link(start_url, start_url)
        if not start:
            raise ValueError("Enter a valid http(s) URL.")
        queue_urls, seen = deque([start]), set()
        best = None
        keywords = ("admin", "dashboard", "post", "article", "content", "create", "new", "edit", "write")
        while queue_urls and len(seen) < max_pages:
            current = queue_urls.popleft()
            if current in seen or not self._same_site(current, start):
                continue
            seen.add(current)
            try:
                snapshot = self._navigate_embedded(current)
                fields = snapshot.get("fields", [])
                path_title = (urlparse(current).path + " " + snapshot.get("title", "")).lower()
                score = len(fields) + sum(3 for word in keywords if word in path_title)
                if fields and (best is None or score > best[0]):
                    best = (score, current, fields)
                for href in snapshot.get("links", []):
                    target = self._clean_link(current, href)
                    if target and self._same_site(target, start) and target not in seen:
                        queue_urls.append(target)
            except Exception as err:
                self.log(f"Page skipped: {current} ({str(err)[:120]})")
        self.log(f"Form search checked {len(seen)} pages.")
        return (best[1], best[2]) if best else (None, [])

    def _run_editor(self, url, task):
        try:
            with self.browser_action_lock:
                target_url, _ = self._discover_embedded_form(url, max_pages=30)
                if not target_url:
                    self.log("[!] No accessible content form was found in the embedded browser.")
                    self._speak_in_browser(self._speech_message("content_missing"))
                    return
                snapshot = self._navigate_embedded(target_url)
                fields = snapshot.get("fields", [])
                if not fields:
                    self.log("[!] No fillable fields were found.")
                    return
                self.log(f"Found {len(fields)} fields; generating Turkish content.")
                prompt = f"""
Task: {task}
Current page URL/title: {snapshot.get('url')} / {snapshot.get('title')}
Visible form fields: {json.dumps(fields, ensure_ascii=False)}
Return only a valid JSON object. Keys must be the exact selector strings. Values must be Turkish text suitable for the task. Do not fill fields unrelated to the content task.
"""
                raw = self.call_ai([{"role": "user", "content": prompt}])
                match = re.search(r"\{.*\}", raw, re.DOTALL)
                if not match:
                    raise ValueError("Model did not return valid JSON.")
                data = json.loads(match.group(0))
                result = self._webview_request("fill", data)
                self.log(f"In-app browser filled {result.get('filled', 0)} fields.")
                if result.get("skipped"):
                    self.log("Some fields were skipped: " + "; ".join(result["skipped"][:5]))
                if self.auto_submit_var.get():
                    submitted = self._webview_request("submit").get("submitted")
                    self.log("Form submitted." if submitted else "Submit button was not found.")
                else:
                    self.log("Review the form in the in-app browser, then save it yourself.")
                    self._speak_in_browser(self._speech_message("content_done"))
        except Exception as e:
            self.log(f"[!] Editor error: {e}")
        finally:
            self.after(0, lambda: self.editor_btn.configure(state="normal"))
            self.after(0, lambda: self._set_status(self.tr("ready"), SUCCESS))

    @staticmethod
    def _same_site(url, origin):
        parsed, base = urlparse(url), urlparse(origin)
        return parsed.scheme in ("http", "https") and parsed.netloc.lower() == base.netloc.lower()

    @staticmethod
    def _clean_link(base_url, href):
        if not href:
            return None
        target = urldefrag(urljoin(base_url, href))[0]
        parsed = urlparse(target)
        if parsed.scheme not in ("http", "https") or parsed.username or parsed.password:
            return None
        if any(word in parsed.path.lower().split("/") for word in ("logout", "signout", "delete", "destroy")):
            return None
        return target

    def _build_browser_page(self):
        frame = ctk.CTkFrame(self.page_container, fg_color="transparent")
        ctk.CTkLabel(frame, text=self.tr("browser_title"), font=("Segoe UI", 22, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", pady=(0, 8))
        self.browser_tab_bar = ctk.CTkFrame(frame, fg_color=BG_SIDEBAR, corner_radius=8)
        self.browser_tab_bar.pack(fill="x", pady=(0, 6))
        self.browser_tab_buttons = {}
        self.browser_tabs_frame = ctk.CTkFrame(self.browser_tab_bar, fg_color="transparent")
        self.browser_tabs_frame.pack(side="left", fill="x", expand=True, padx=5, pady=4)
        ctk.CTkButton(self.browser_tab_bar, text=self.tr("plus"), width=34, height=30, command=self.add_browser_tab).pack(side="right", padx=5, pady=4)
        self._refresh_browser_tabs()

        toolbar = ctk.CTkFrame(frame, fg_color=BG_SIDEBAR, corner_radius=10)
        toolbar.pack(fill="x", pady=(0, 8))
        toolbar.grid_columnconfigure(0, weight=1)
        self.browser_url_entry = ctk.CTkEntry(toolbar, placeholder_text="https://www.google.com", height=34, fg_color=BG_INPUT, border_color="#2e3646")
        self.browser_url_entry.grid(row=0, column=0, sticky="ew", padx=(8, 5), pady=6)
        self.browser_url_entry.bind("<Return>", lambda _event: self.open_browser_url(self.browser_url_entry.get()))
        ctk.CTkButton(toolbar, text=self.tr("go"), width=50, height=30, command=lambda: self.open_browser_url(self.browser_url_entry.get())).grid(row=0, column=1, padx=2)
        ctk.CTkButton(toolbar, text=self.tr("back"), width=48, height=30, command=self.browser_back).grid(row=0, column=2, padx=2)
        ctk.CTkButton(toolbar, text=self.tr("forward"), width=48, height=30, command=self.browser_forward).grid(row=0, column=3, padx=2)
        ctk.CTkButton(toolbar, text=self.tr("reload"), width=55, height=30, command=self.browser_reload).grid(row=0, column=4, padx=(2, 7))

        body = ctk.CTkFrame(frame, fg_color="transparent")
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(0, weight=1)
        body.grid_rowconfigure(0, weight=1)
        self.browser_host = ctk.CTkFrame(body, fg_color="#000000", corner_radius=8)
        self.browser_host.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.browser_task_panel = ctk.CTkFrame(body, fg_color=BG_SIDEBAR, corner_radius=10, width=250)
        self.browser_task_panel.grid(row=0, column=1, sticky="nsew")
        self.browser_task_panel.grid_propagate(False)
        ctk.CTkLabel(self.browser_task_panel, text=self.tr("task_title"), font=("Segoe UI", 12, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=12, pady=(12, 4))
        ctk.CTkLabel(self.browser_task_panel, text=self.tr("task_hint"), font=("Segoe UI", 10), text_color=TEXT_MUTED, wraplength=215).pack(anchor="w", padx=12, pady=(0, 6))
        self.browser_task = ctk.CTkTextbox(self.browser_task_panel, height=150, fg_color=BG_INPUT, border_color="#2e3646", border_width=1)
        self.browser_task.pack(fill="x", padx=10, pady=(0, 8))
        self.browser_task.insert("1.0", self.tr("task_default"))
        ctk.CTkButton(self.browser_task_panel, text=self.tr("fill"), height=38, fg_color=ACCENT, command=self.start_browser_task).pack(fill="x", padx=10, pady=4)
        ctk.CTkButton(self.browser_task_panel, text=self.tr("scan"), height=34, fg_color=BG_CARD, command=lambda: self.start_bug_scan(self.browser_url)).pack(fill="x", padx=10, pady=4)
        return frame

    def _browser_injected_script(self):
        return r'''(() => {
  const emit = data => { try { window.asurBridgeEvent(JSON.stringify(data)); } catch (_) {} };
  window.__asurAgentRun = (id, action, payload) => {
    const done = data => emit({type:"response", id, data});
    if (action === "snapshot") {
      const selectorFor = e => {
        const key = "data-asur-agent-control";
        if (!e.hasAttribute(key)) e.setAttribute(key, Math.random().toString(36).slice(2, 10));
        return `[${key}="${e.getAttribute(key)}"]`;
      };
      const fields = [...document.querySelectorAll("input,textarea,select,[contenteditable=\"true\"]")]
        .filter(e => !["hidden","password","file","submit","button","checkbox","radio"].includes((e.type||"").toLowerCase()))
        .map(e => ({selector:selectorFor(e),tag:e.tagName.toLowerCase(),type:e.type||"text",placeholder:e.placeholder||"",label:e.labels?[...e.labels].map(x=>x.innerText).join(" "):"",value:e.isContentEditable?e.innerText:(e.value||"")})).slice(0,40);
      const controls = [...document.querySelectorAll("a[href],button,[role=button]")]
        .filter(e => e.getClientRects().length)
        .slice(0,100)
        .map(e => ({selector:selectorFor(e),tag:e.tagName.toLowerCase(),text:(e.innerText||e.getAttribute("aria-label")||"").trim().slice(0,160),href:e.href||""}));
      done({url:location.href,title:document.title,text:document.body?document.body.innerText.slice(0,2600):"",fields,controls,links:[...document.querySelectorAll("a[href]")].map(a=>a.href).slice(0,150)});
    } else if (action === "fill") {
      let filled=0, skipped=[];
      for (const [selector,value] of Object.entries(payload||{})) {
        try { const e=document.querySelector(selector); if(!e) throw new Error("missing");
          if(e.tagName.toLowerCase()==="select"){const o=[...e.options].find(x=>x.label===String(value)||x.value===String(value)); if(!o) throw new Error("option missing"); e.value=o.value;}
          else if(e.isContentEditable){e.innerText=String(value);}
          else {const proto=e.tagName==="TEXTAREA"?HTMLTextAreaElement.prototype:HTMLInputElement.prototype; const setter=Object.getOwnPropertyDescriptor(proto,"value").set; setter.call(e,String(value));}
          e.dispatchEvent(new Event("input",{bubbles:true})); e.dispatchEvent(new Event("change",{bubbles:true})); filled++;
        } catch(err){skipped.push(selector+": "+err.message)}
      }
      done({filled,skipped});
    } else if (action === "click") {
      const e=document.querySelector(payload&&payload.selector);
      if(!e){done({clicked:false,error:"control not found"});return;}
      e.scrollIntoView({block:"center"}); e.click(); done({clicked:true});
    } else if (action === "submit") {
      const field=payload&&payload.fieldSelector?document.querySelector(payload.fieldSelector):null;
      const form=(payload&&payload.formSelector?document.querySelector(payload.formSelector):null)||(field&&field.closest("form"))||document.querySelector("form");
      const buttons=form?[...form.querySelectorAll('button[type="submit"],input[type="submit"],button')]:[];
      const b=buttons.find(x=>{const label=(x.innerText||x.value||x.getAttribute("aria-label")||"").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"");return /save|update|kaydet|guncelle|speichern/i.test(label)&&!/publish|delete|remove|sil|veroffentlichen/i.test(label);});
      if(b){b.click();done({submitted:true});}else{done({submitted:false});}
    } else if (action === "speak") {
      try { speechSynthesis.cancel(); const u=new SpeechSynthesisUtterance(String(payload||"")); u.lang="tr-TR"; speechSynthesis.speak(u); done({spoken:true}); }
      catch(err){done({error:err.message});}
    }
  };
  let last="";
  setInterval(()=>{if(location.href!==last&&document.readyState!=="loading"){last=location.href;emit({type:"url",url:last,title:document.title});}},500);
  const originalError=console.error.bind(console);
  console.error=(...a)=>{emit({type:"console",text:a.map(String).join(" ").slice(0,400)});originalError(...a);};
  addEventListener("error",e=>emit({type:"console",text:(e.message||"page error").slice(0,400)}));
  addEventListener("unhandledrejection",e=>emit({type:"console",text:String(e.reason).slice(0,400)}));
  const originalFetch=window.fetch;
  window.fetch=function(...args){return originalFetch.apply(this,args).then(r=>{if(r.status>=400)emit({type:"http",text:r.status+" "+r.url});return r;});};
  const xo=XMLHttpRequest.prototype.open, xs=XMLHttpRequest.prototype.send;
  XMLHttpRequest.prototype.open=function(m,u,...r){this.__asurUrl=u;return xo.call(this,m,u,...r);};
  XMLHttpRequest.prototype.send=function(...a){this.addEventListener("load",()=>{if(this.status>=400)emit({type:"http",text:this.status+" "+this.__asurUrl});});return xs.apply(this,a);};
})();'''

    def _initialize_embedded_browser(self):
        if self.browser_view is not None:
            return
        if TkWebview is None:
            self.log("[!] TkWebView package could not be loaded.")
            return
        try:
            self.browser_view = TkWebview(self.browser_host, width=900, height=540)
            self.browser_view.pack(fill="both", expand=True)
            self.browser_view.bindjs("asurBridgeEvent", self._on_browser_bridge_event)
            self.browser_view.init(self._browser_injected_script())
            self.browser_view.navigate(self.browser_url or "https://www.google.com")
            self.bind_all("<Button-1>", lambda event: event.widget.focus_force(), add="+")
        except Exception as e:
            self.browser_view = None
            self.log(f"[!] Embedded browser failed: {e}")

    def _on_browser_bridge_event(self, payload):
        try:
            event = json.loads(payload)
        except Exception:
            return
        kind = event.get("type")
        if kind == "response":
            response_queue = self.browser_responses.get(event.get("id"))
            if response_queue:
                response_queue.put(event.get("data", {}))
        elif kind == "url":
            self.browser_url = event.get("url", "")
            title = event.get("title", "")
            self.after(0, lambda value=self.browser_url, page_title=title: self._set_browser_url(value, page_title))
        elif kind in ("console", "http"):
            self.browser_scan_events.append(f"{kind}: {event.get('text','')}")

    def _set_browser_url(self, url, title=None):
        if self.browser_url_entry.winfo_exists():
            self.browser_url_entry.delete(0, "end")
            self.browser_url_entry.insert(0, url)
        for tab in self.browser_tabs:
            if tab["id"] == self.active_browser_tab:
                tab["url"] = url
                if title:
                    tab["title"] = title or urlparse(url).netloc or "Sekme"
                self._refresh_browser_tabs()
                break

    def _refresh_browser_tabs(self):
        if not hasattr(self, "browser_tabs_frame"):
            return
        for child in self.browser_tabs_frame.winfo_children():
            child.destroy()
        self.browser_tab_buttons = {}
        for tab in self.browser_tabs:
            tab_frame = ctk.CTkFrame(self.browser_tabs_frame, fg_color="transparent")
            tab_frame.pack(side="left", padx=2)
            button = ctk.CTkButton(
                tab_frame, text=tab.get("title") or "Sekme", width=150, height=30,
                anchor="w", fg_color=BG_CARD if tab["id"] == self.active_browser_tab else "transparent",
                hover_color="#2a3140", command=lambda key=tab["id"]: self.select_browser_tab(key),
            )
            button.pack(side="left")
            ctk.CTkButton(
                tab_frame, text="x", width=26, height=30, fg_color="transparent", hover_color="#3a2025",
                command=lambda key=tab["id"]: self.close_browser_tab(key),
            ).pack(side="left")
            self.browser_tab_buttons[tab["id"]] = button

    def add_browser_tab(self, url="https://www.google.com"):
        tab = {"id": uuid.uuid4().hex, "url": url, "title": "Google" if "google." in url else "Yeni Sekme"}
        self.browser_tabs.append(tab)
        self.active_browser_tab = tab["id"]
        self._refresh_browser_tabs()
        self.open_browser_url(url)

    def select_browser_tab(self, tab_id):
        tab = next((item for item in self.browser_tabs if item["id"] == tab_id), None)
        if not tab:
            return
        self.active_browser_tab = tab_id
        self._refresh_browser_tabs()
        self.browser_url_entry.delete(0, "end")
        self.browser_url_entry.insert(0, tab["url"])
        if self.browser_view:
            self.browser_view.navigate(tab["url"])

    def close_browser_tab(self, tab_id):
        if len(self.browser_tabs) == 1:
            self.browser_tabs[0].update(url="https://www.google.com", title="Google")
            self.active_browser_tab = self.browser_tabs[0]["id"]
            self.open_browser_url("https://www.google.com")
            self._refresh_browser_tabs()
            return
        index = next((i for i, item in enumerate(self.browser_tabs) if item["id"] == tab_id), -1)
        if index < 0:
            return
        was_active = self.browser_tabs[index]["id"] == self.active_browser_tab
        self.browser_tabs.pop(index)
        if was_active:
            self.active_browser_tab = self.browser_tabs[max(0, index - 1)]["id"]
        self._refresh_browser_tabs()
        if was_active:
            self.select_browser_tab(self.active_browser_tab)

    def open_browser_url(self, url):
        url = url.strip()
        if not url:
            return
        if "://" not in url:
            url = "https://" + url
        self.browser_url = url
        for tab in self.browser_tabs:
            if tab["id"] == self.active_browser_tab:
                tab["url"] = url
                tab["title"] = urlparse(url).netloc or "Sekme"
                break
        self._refresh_browser_tabs()
        if self.browser_view is None:
            self._initialize_embedded_browser()
        if self.browser_view:
            self.browser_view.navigate(url)

    def browser_back(self):
        if self.browser_view:
            self.browser_view.go_back()

    def browser_forward(self):
        if self.browser_view:
            self.browser_view.go_forward()

    def browser_reload(self):
        if self.browser_view:
            self.browser_view.reload()

    def start_browser_task(self):
        url = self.browser_url_entry.get().strip() or self.browser_url
        task = self.browser_task.get("1.0", "end").strip()
        normalized = self._normalize_voice_text(task)
        if any(word in normalized for word in ("translate", "translation", "cevir", "ingilizce", "english", "englisch", "uberset", "uebersetz")) and any(word in normalized for word in ("content", "icerik", "inhalt", "sistemdeki", "tum icerik", "butun icerik")):
            self.start_browser_agent_task(task)
            return
        self.start_editor(url, task)

    def _webview_request(self, action, payload=None, timeout=15):
        if not self.browser_view:
            raise RuntimeError("In-app browser is not ready.")
        request_id = uuid.uuid4().hex
        response_queue = queue.Queue(maxsize=1)
        self.browser_responses[request_id] = response_queue
        script = f"window.__asurAgentRun({json.dumps(request_id)},{json.dumps(action)},{json.dumps(payload)});"
        try:
            self.browser_view.dispatch(lambda: self.browser_view.eval(script))
            return response_queue.get(timeout=timeout)
        finally:
            self.browser_responses.pop(request_id, None)

    def _set_voice_state(self, state, message=None):
        self.voice_state = state
        labels = {
            "idle": self.tr("ready"),
            "listening": self.tr("listening"),
            "thinking": self.tr("thinking"),
            "speaking": self.tr("speaking"),
        }
        text = message or labels.get(state, self.tr("ready"))
        self.after(0, lambda value=text: self.voice_state_label.configure(text=value))
        self.after(0, self._refresh_voice_ui)

    def _animate_voice_assistant(self):
        if not hasattr(self, "voice_canvas") or not self.voice_canvas.winfo_exists():
            return
        canvas = self.voice_canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 180)
        height = max(canvas.winfo_height(), 36)
        bars = 36
        gap = width / (bars + 1)
        phase = time.monotonic()
        for index in range(bars):
            position = index / max(1, bars - 1)
            if self.voice_state == "listening":
                envelope = 0.25 + 0.75 * abs(math.sin(position * math.pi))
                wave = 0.22 + 0.78 * abs(math.sin(phase * 8.0 + index * 0.47))
                strength = self.voice_level * envelope * wave
                bar_height = 3 + strength * (height - 6)
            elif self.voice_state == "speaking":
                envelope = 0.2 + 0.8 * abs(math.sin(position * math.pi))
                strength = envelope * (0.28 + 0.72 * abs(math.sin(phase * 5.2 + index * 0.39)))
                bar_height = 3 + strength * (height - 6)
            elif self.voice_state == "thinking":
                distance = abs((index / bars - (phase * 0.55) % 1.0 + 0.5) % 1.0 - 0.5)
                bar_height = 3 + max(0, 1.0 - distance * 5.5) * (height - 7)
            else:
                bar_height = 3
            x = (index + 1) * gap
            top = (height - bar_height) / 2
            bottom = (height + bar_height) / 2
            glow = "#12395f" if self.voice_state != "idle" else "#273341"
            color = "#38bdf8" if index % 4 else "#60a5fa"
            canvas.create_line(x, top, x, bottom, fill=glow, width=7, capstyle="round")
            canvas.create_line(x, top, x, bottom, fill=color, width=3, capstyle="round")
        self.after(45, self._animate_voice_assistant)

    def _refresh_voice_ui(self):
        if not hasattr(self, "voice_button"):
            return
        self.voice_button.configure(text=self.tr("release_to_send") if self.voice_recording else self.tr("press_to_talk"))
        if not self.voice_recording and self.voice_state == "listening":
            self.voice_state_label.configure(text=self.tr("ready"))

    def begin_voice_capture(self, _event=None):
        if self.voice_recording:
            return "break"
        if sd is None:
            self._set_voice_state("idle", "Microphone package unavailable")
            self.log("[!] sounddevice could not be loaded.")
            return "break"
        api_key = self.config.get("groq_key", "").strip()
        if not api_key:
            self._set_voice_state("idle", self.tr("voice_key"))
            self.log("[!] Add a Groq API key to enable voice commands.")
            return "break"
        self.voice_stop_event = threading.Event()
        self.voice_recording = True
        self.voice_level = 0.0
        self._set_voice_state("listening", self.tr("listening"))
        threading.Thread(target=self._record_push_to_talk, args=(api_key, self.voice_stop_event), daemon=True).start()
        return "break"

    def end_voice_capture(self, _event=None):
        if self.voice_recording and self.voice_stop_event:
            self.voice_stop_event.set()
            self._set_voice_state("thinking", self.tr("thinking"))
        return "break"

    def _record_push_to_talk(self, api_key, stop_event):
        chunks = []

        def callback(indata, frames, time_info, status):
            if stop_event.is_set():
                return
            raw = bytes(indata)
            chunks.append(raw)
            try:
                samples = memoryview(raw).cast("h")
                rms = math.sqrt(sum(sample * sample for sample in samples) / max(len(samples), 1))
                self.voice_level = min(1.0, rms / 3400.0)
            except Exception:
                pass

        try:
            with sd.RawInputStream(samplerate=16000, channels=1, dtype="int16", blocksize=1024, callback=callback):
                while not stop_event.wait(0.04):
                    pass
            audio = b"".join(chunks)
            self.voice_recording = False
            self.voice_stop_event = None
            self.after(0, self._refresh_voice_ui)
            if len(audio) < 10000:
                self._set_voice_state("idle", "No speech captured")
                return
            self._transcribe_segment(audio, api_key)
        except Exception as error:
            self.voice_recording = False
            self.voice_stop_event = None
            self.voice_level = 0.0
            self.log(f"[!] Microphone error: {error}")
            self._set_voice_state("idle", "Microphone unavailable")

    def _transcribe_segment(self, audio, api_key):
        accepted = False
        try:
            wav_buffer = io.BytesIO()
            with wave.open(wav_buffer, "wb") as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(16000)
                wav_file.writeframes(audio)
            response = requests.post(
                "https://api.groq.com/openai/v1/audio/transcriptions",
                headers={"Authorization": f"Bearer {api_key}"},
                data={"model": "whisper-large-v3-turbo", "language": self.language, "response_format": "json"},
                files={"file": ("voice.wav", wav_buffer.getvalue(), "audio/wav")},
                timeout=90,
            )
            response.raise_for_status()
            transcript = response.json().get("text", "").strip()
            if transcript:
                accepted = True
                self.log(f"Voice command: {transcript}")
                self.after(0, lambda value=transcript: self._handle_voice_command(value))
            else:
                self._set_voice_state("idle", "No speech recognized")
        except Exception as error:
            self.log(f"[!] Voice transcription error: {error}")
            self._set_voice_state("idle", "Voice recognition error")
        finally:
            self.voice_level = 0.0
            if not accepted:
                self.after(0, self._refresh_voice_ui)

    def _speech_message(self, key):
        messages = {
            "test": {"en": "Hello, this is a voice test.", "de": "Hallo, dies ist ein Sprachtest.", "tr": "Merhaba, bu bir ses testi."},
            "no_page": {"en": "Open a page in the browser first.", "de": "Öffne zuerst eine Seite im Browser.", "tr": "Önce tarayıcıda bir sayfa aç."},
            "bug_start": {"en": "I am starting the bug scan.", "de": "Ich starte die Fehlersuche.", "tr": "Bug taramasını başlatıyorum."},
            "analysis_start": {"en": "I am starting the product analysis.", "de": "Ich starte die Produktanalyse.", "tr": "Ürün analizini başlatıyorum."},
            "content_start": {"en": "I found the page and am filling in the content.", "de": "Ich habe die Seite gefunden und fülle den Inhalt aus.", "tr": "Sayfanın adresini aldım. İçerik alanlarını dolduruyorum."},
            "content_missing": {"en": "I could not find an accessible content form.", "de": "Ich konnte kein zugängliches Inhaltsformular finden.", "tr": "Ulaşılabilen bir içerik formu bulamadım."},
            "content_done": {"en": "The form is filled. Please review it and save.", "de": "Das Formular ist ausgefüllt. Bitte prüfe es und speichere es.", "tr": "İçerik forma yazıldı. Kontrol edip kaydedebilirsin."},
            "task_error": {"en": "There was an error creating the response.", "de": "Beim Erstellen der Antwort ist ein Fehler aufgetreten.", "tr": "Yanıt oluştururken bir hata oldu."},
            "bug_done": {"en": "The bug scan is complete. The report is ready.", "de": "Die Fehlersuche ist abgeschlossen. Der Bericht ist bereit.", "tr": "Bug taraması tamamlandı. Rapor hazır."},
            "analysis_done": {"en": "The product and competitor analysis is complete.", "de": "Die Produkt- und Wettbewerbsanalyse ist abgeschlossen.", "tr": "Ürün ve rakip analizi tamamlandı."},
        }
        return messages.get(key, {}).get(self.language, messages.get(key, {}).get("en", ""))

    def _speak_in_browser(self, text):
        self._set_voice_state("speaking")
        threading.Thread(target=self._speak_text, args=(str(text or ""), self.language), daemon=True).start()

    def _speak_text(self, text, language):
        try:
            speech_engine = self.config.get("speech_engine", "Piper (Local)")
            if speech_engine == "Piper (Local)":
                try:
                    self._speak_with_piper(text, language)
                    return
                except Exception as error:
                    self.log(f"[!] Piper voice unavailable; using Windows voice: {error}")

            api_key = self.config.get("elevenlabs_key", "").strip()
            voice_id = self.config.get(f"elevenlabs_voice_id_{language}", "").strip()
            if speech_engine == "ElevenLabs" and api_key and voice_id and not self.elevenlabs_quota_blocked:
                try:
                    response = requests.post(
                        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=pcm_16000",
                        headers={"xi-api-key": api_key, "Content-Type": "application/json"},
                        json={"text": text[:5000], "model_id": "eleven_multilingual_v2"},
                        timeout=90,
                    )
                    if response.status_code == 402:
                        self.elevenlabs_quota_blocked = True
                        detail = response.text[:500].replace("\n", " ").strip()
                        self.log(f"[!] ElevenLabs returned HTTP 402. Check API credits and whether this voice is enabled for API use. Details: {detail or 'No response details.'} Using Windows voice for this session.")
                        raise RuntimeError("ElevenLabs rejected the request; see the preceding log line for its detail.")
                    response.raise_for_status()
                    self._play_pcm_audio(response.content)
                    return
                except Exception as error:
                    if not self.elevenlabs_quota_blocked:
                        self.log(f"[!] ElevenLabs speech failed; using Windows voice: {error}")

            if os.name != "nt":
                raise RuntimeError("Windows speech output is unavailable on this platform.")
            encoded_text = base64.b64encode(text.encode("utf-8")).decode("ascii")
            script = (
                "$text=[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('" + encoded_text + "')); "
                "Add-Type -AssemblyName System.Speech; "
                "$v=New-Object System.Speech.Synthesis.SpeechSynthesizer; $v.Speak($text); $v.Dispose()"
            )
            encoded_script = base64.b64encode(script.encode("utf-16le")).decode("ascii")
            subprocess.run(
                ["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded_script],
                check=True,
                timeout=180,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
        except Exception as error:
            self.log(f"[!] Speech output unavailable: {error}")
        finally:
            self.voice_level = 0.0
            self._set_voice_state("idle")

    def _speak_with_piper(self, text, language):
        if not os.path.isfile(PIPER_EXE_PATH):
            raise FileNotFoundError(f"Piper executable is missing: {PIPER_EXE_PATH}")
        models = {
            "en": "en_US-lessac-medium.onnx",
            "de": "de_DE-thorsten-medium.onnx",
            "tr": "tr_TR-dfki-medium.onnx",
        }
        model_path = os.path.join(PIPER_MODEL_DIR, models.get(language, models["en"]))
        config_path = model_path + ".json"
        if not os.path.isfile(model_path) or not os.path.isfile(config_path):
            raise FileNotFoundError(f"Piper model or config is missing: {model_path}")

        import winsound

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as audio_file:
            audio_path = audio_file.name
        try:
            result = subprocess.run(
                [PIPER_EXE_PATH, "--model", model_path, "--config", config_path, "--output_file", audio_path, "--quiet"],
                input=text.encode("utf-8"),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=120,
            )
            if result.returncode != 0 or not os.path.isfile(audio_path) or os.path.getsize(audio_path) < 44:
                detail = result.stderr.decode("utf-8", errors="replace")[:400]
                raise RuntimeError(detail or f"Piper exited with code {result.returncode}.")
            winsound.PlaySound(audio_path, winsound.SND_FILENAME)
        finally:
            try:
                os.remove(audio_path)
            except OSError:
                pass

    @staticmethod
    def _play_pcm_audio(audio):
        if not audio:
            raise RuntimeError("ElevenLabs returned an empty audio response.")
        import winsound

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as audio_file:
            audio_path = audio_file.name
        try:
            with wave.open(audio_path, "wb") as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(16000)
                wav_file.writeframes(audio)
            winsound.PlaySound(audio_path, winsound.SND_FILENAME)
        finally:
            try:
                os.remove(audio_path)
            except OSError:
                pass

    @staticmethod
    def _normalize_voice_text(text):
        value = (text or "").lower().translate(str.maketrans("\u00e7\u011f\u0131\u00f6\u015f\u00fc", "cgiosu"))
        return value.replace("ä", "a").replace("ö", "o").replace("ü", "u").replace("ß", "ss")

    def _handle_voice_command(self, text):
        self.log(f"Voice command: {text}")
        if self._dispatch_agent_command(text, source="voice"):
            return
        normalized = self._normalize_voice_text(text)
        current_url = self.browser_url
        if not current_url:
            self._speak_in_browser(self._speech_message("no_page"))
            return
        if any(word in normalized for word in ("bug", "hata tara", "siteyi tara", "scan website", "check website", "website testen", "fehler suchen")):
            self.start_bug_scan(current_url)
            self._speak_in_browser(self._speech_message("bug_start"))
        elif (("urun" in normalized or "rakip" in normalized or "product" in normalized or "competitor" in normalized or "produkt" in normalized or "wettbewerb" in normalized) and any(word in normalized for word in ("analiz", "analysis", "analyse"))):
            self.analysis_product_url.delete(0, "end")
            self.analysis_product_url.insert(0, current_url)
            self.switch_page("analysis")
            self.start_analysis()
            self._speak_in_browser(self._speech_message("analysis_start"))
        elif any(word in normalized for word in ("icerik", "content", "inhalt")) and any(word in normalized for word in ("doldur", "yaz", "fill", "write", "ausfullen", "schreib")):
            task = f"The user gave this voice command: {text}. Fill the appropriate content fields on this page professionally in {self.language_name()}."
            self.start_editor(current_url, task)
            self._speak_in_browser(self._speech_message("content_start"))
        else:
            threading.Thread(target=self._run_voice_chat, args=(text, current_url), daemon=True).start()

    def _run_voice_chat(self, text, current_url):
        try:
            reply = self.call_ai([{"role": "user", "content": f"The user said by voice: {text}\nCurrent browser page: {current_url}\nReply briefly and naturally in {self.language_name()}. Do not change the web page unless the user clearly asked for an action."}])
            self.after(0, lambda: self._add_chat_bubble("Asur Agent", reply, is_user=False))
            self._speak_in_browser(reply)
        except Exception as e:
            self.log(f"[!] Voice reply error: {e}")
            self._speak_in_browser(self._speech_message("task_error"))

    # ---------------------------------------------------------
    # SAYFA 3: BUG KONTROLÖR
    # ---------------------------------------------------------
    def _build_bug_page(self):
        frame = ctk.CTkFrame(self.page_container, fg_color="transparent")
        ctk.CTkLabel(
            frame, text=self.tr("bug_title"), font=("Segoe UI", 22, "bold"), text_color=TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 12))

        card = ctk.CTkScrollableFrame(frame, fg_color=BG_SIDEBAR, corner_radius=12)
        card.pack(fill="both", expand=True)

        ctk.CTkLabel(
            card, text=self.tr("bug_url"), font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=18, pady=(16, 4))
        self.bug_url = ctk.CTkEntry(
            card,
            placeholder_text="https://example.com",
            height=38,
            fg_color=BG_INPUT,
            border_color="#2e3646",
        )
        self.bug_url.pack(fill="x", padx=18)
        ctk.CTkLabel(card, text=self.tr("bug_hint"), font=("Segoe UI", 10), text_color=TEXT_MUTED).pack(anchor="w", padx=18, pady=(4, 0))

        self.bug_btn = ctk.CTkButton(
            card,
            text="🐞 Sayfayı Tara ve Raporla",
            height=40,
            corner_radius=8,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            font=("Segoe UI", 13, "bold"),
            command=self.start_bug_scan,
        )
        self.bug_btn.pack(anchor="w", padx=18, pady=12)
        self.bug_btn.configure(text=self.tr("bug_scan"))

        self.bug_report = ctk.CTkTextbox(
            card, fg_color=BG_INPUT, font=("Segoe UI", 12), corner_radius=8
        )
        self.bug_report.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        return frame

    def start_bug_scan(self, url=None):
        url = (url or self.bug_url.get()).strip()
        if not url:
            self.log("[!] Enter a site URL to scan.")
            return
        self._record_activity("Website scan started")
        self.bug_url.delete(0, "end")
        self.bug_url.insert(0, url)
        self.bug_report.delete("1.0", "end")
        self.bug_btn.configure(state="disabled")
        self._set_status("Scanning...", WARNING)
        if self.browser_view is None:
            self.switch_page("browser")
        if url != self.browser_url:
            self.open_browser_url(url)
        self.switch_page("browser")
        threading.Thread(target=self._run_bug_scan, args=(url,), daemon=True).start()

    def _run_bug_scan(self, url):
        try:
            console_errors, failed_requests, page_summaries = [], [], []
            with self.browser_action_lock:
                self.browser_scan_events.clear()
                start = self._clean_link(url, url)
                if not start:
                    raise ValueError("Enter a valid http(s) URL.")
                queue_urls, seen = deque([start]), set()
                self.log(f"In-app bug scan started: {start}")
                while queue_urls and len(seen) < 30:
                    current = queue_urls.popleft()
                    if current in seen or not self._same_site(current, start):
                        continue
                    seen.add(current)
                    try:
                        snapshot = self._navigate_embedded(current)
                        page_summaries.append({"url": snapshot.get("url", current), "title": snapshot.get("title", ""), "body": snapshot.get("text", "")[:1200]})
                        for href in snapshot.get("links", []):
                            target = self._clean_link(current, href)
                            if target and self._same_site(target, start) and target not in seen:
                                queue_urls.append(target)
                    except Exception as err:
                        failed_requests.append(f"Page failed - {current}: {str(err)[:180]}")
                for event in self.browser_scan_events:
                    if event.startswith("console:"):
                        console_errors.append(event[8:])
                    elif event.startswith("http:"):
                        failed_requests.append(event[5:])

            self.log(f"Scan finished. Pages: {len(seen)} | Console: {len(console_errors)} | HTTP errors: {len(failed_requests)}")
            prompt = f"""
Analyze these public pages for likely bugs and user-facing errors.
Pages (URL, title, visible text): {json.dumps(page_summaries, ensure_ascii=False)}
Browser console/runtime errors: {console_errors}
Failed fetch/XHR responses and page errors: {failed_requests}
Write a clear report in {self.language_name()} with evidence, severity, and concrete fixes. Separate confirmed browser errors from possible UX issues. Do not claim a bug without evidence.
"""
            report = self.call_ai([{"role": "user", "content": prompt}])
            self.after(0, lambda: self.bug_report.insert("end", report))
            self._speak_in_browser(self._speech_message("bug_done"))
        except Exception as e:
            self.log(f"[!] Bug scan error: {e}")
            self.after(0, lambda: self.bug_report.insert("end", f"Bug scan error: {e}"))
        finally:
            self.after(0, lambda: self.bug_btn.configure(state="normal"))
            self.after(0, lambda: self._set_status("Ready", SUCCESS))
            self.after(0, lambda: self.switch_page("bug"))

    # ---------------------------------------------------------
    # PAGE: PRODUCT AND COMPETITOR ANALYSIS
    # ---------------------------------------------------------
    def _build_analysis_page(self):
        frame = ctk.CTkFrame(self.page_container, fg_color="transparent")
        ctk.CTkLabel(frame, text=self.tr("analysis_title"), font=("Segoe UI", 22, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", pady=(0, 12))
        card = ctk.CTkScrollableFrame(frame, fg_color=BG_SIDEBAR, corner_radius=12)
        card.pack(fill="both", expand=True)

        ctk.CTkLabel(card, text=self.tr("analysis_url"), font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(16, 4))
        self.analysis_product_url = ctk.CTkEntry(card, placeholder_text="https://product.example", height=38, fg_color=BG_INPUT, border_color="#2e3646")
        self.analysis_product_url.pack(fill="x", padx=18)

        ctk.CTkLabel(card, text=self.tr("competitor_urls"), font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(12, 4))
        self.analysis_competitor_urls = ctk.CTkTextbox(card, height=80, fg_color=BG_INPUT, border_color="#2e3646", border_width=1)
        self.analysis_competitor_urls.pack(fill="x", padx=18)

        ctk.CTkLabel(card, text=self.tr("analysis_request"), font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(12, 4))
        self.analysis_task = ctk.CTkTextbox(card, height=80, fg_color=BG_INPUT, border_color="#2e3646", border_width=1)
        self.analysis_task.pack(fill="x", padx=18)
        self.analysis_task.insert("1.0", "\u00dcr\u00fcn konumland\u0131rmas\u0131n\u0131, hedef kitleyi, g\u00fc\u00e7l\u00fc ve zay\u0131f y\u00f6nleri, i\u00e7erik/UX farklar\u0131n\u0131 ve uygulanabilir f\u0131rsatlar\u0131 kar\u015f\u0131la\u015ft\u0131r.")

        self.analysis_task.delete("1.0", "end")
        self.analysis_task.insert("1.0", self.tr("analysis_default"))
        self.analysis_btn = ctk.CTkButton(card, text=self.tr("analysis_start"), command=self.start_analysis, height=40, fg_color=ACCENT, hover_color=ACCENT_HOVER)
        self.analysis_btn.pack(anchor="w", padx=18, pady=12)
        self.analysis_report = ctk.CTkTextbox(card, height=220, fg_color=BG_INPUT, font=("Segoe UI", 12), corner_radius=8)
        self.analysis_report.pack(fill="both", expand=True, padx=18, pady=(0, 18))
        return frame

    def start_analysis(self):
        product_url = self.analysis_product_url.get().strip()
        competitor_urls = [line.strip() for line in self.analysis_competitor_urls.get("1.0", "end").splitlines() if line.strip()]
        task = self.analysis_task.get("1.0", "end").strip()
        if not product_url:
            self.log("[!] Enter your product or website URL.")
            return
        self._record_activity("Product analysis started")
        self.analysis_report.delete("1.0", "end")
        self.analysis_btn.configure(state="disabled")
        self._set_status(self.tr("analyzing"), WARNING)
        if self.browser_view is None:
            self.switch_page("browser")
        self.switch_page("browser")
        threading.Thread(target=self._run_analysis, args=(product_url, competitor_urls, task), daemon=True).start()

    def _crawl_site_snapshot(self, start_url, limit=8):
        start = self._clean_link(start_url, start_url)
        if not start:
            raise ValueError(f"Invalid URL: {start_url}")
        queue_urls, seen, pages = deque([start]), set(), []
        while queue_urls and len(seen) < limit:
            current = queue_urls.popleft()
            if current in seen or not self._same_site(current, start):
                continue
            seen.add(current)
            try:
                snapshot = self._navigate_embedded(current)
                pages.append({"url": snapshot.get("url", current), "title": snapshot.get("title", ""), "text": snapshot.get("text", "")[:1600]})
                for href in snapshot.get("links", []):
                    target = self._clean_link(current, href)
                    if target and self._same_site(target, start) and target not in seen:
                        queue_urls.append(target)
            except Exception as err:
                pages.append({"url": current, "error": str(err)[:160]})
        return pages

    def _run_analysis(self, product_url, competitor_urls, task):
        try:
            snapshots = {}
            with self.browser_action_lock:
                for label, url in [("product", product_url)] + [(f"competitor_{i+1}", url) for i, url in enumerate(competitor_urls[:5])]:
                    self.log(f"Analyzing {label}: {url}")
                    snapshots[label] = self._crawl_site_snapshot(url)
            prompt = f"""
You are doing a product and competitor analysis using only the supplied public page text.
User request: {task}
Collected evidence: {json.dumps(snapshots, ensure_ascii=False)}
Write in {self.language_name()}. Compare positioning, audience, visible features, content, UX, strengths, weaknesses and actionable opportunities. Clearly mark missing evidence. Do not invent prices, traffic, market share or facts absent from the pages.
"""
            report = self.call_ai([{"role": "user", "content": prompt}])
            self.after(0, lambda: self.analysis_report.insert("end", report))
            self._speak_in_browser(self._speech_message("analysis_done"))
        except Exception as e:
            self.after(0, lambda: self.analysis_report.insert("end", f"Analysis error: {e}"))
            self.log(f"[!] Analysis error: {e}")
        finally:
            self.after(0, lambda: self.analysis_btn.configure(state="normal"))
            self.after(0, lambda: self._set_status("Ready", SUCCESS))
            self.after(0, lambda: self.switch_page("analysis"))

    # ---------------------------------------------------------
    # SAYFA 4: API & AYARLAR
    # ---------------------------------------------------------
    def _build_settings_page(self):
        frame = ctk.CTkFrame(self.page_container, fg_color="transparent")
        ctk.CTkLabel(
            frame, text=self.tr("settings_title"), font=("Segoe UI", 22, "bold"), text_color=TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 12))

        card = ctk.CTkScrollableFrame(frame, fg_color=BG_SIDEBAR, corner_radius=12)
        card.pack(fill="both", expand=True)

        ctk.CTkLabel(
            card, text=self.tr("gemini_key_label"), font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=20, pady=(20, 4))
        self.gemini_key_entry = ctk.CTkEntry(
            card,
            placeholder_text="AIza...",
            show="*",
            height=38,
            fg_color=BG_INPUT,
            border_color="#2e3646",
        )
        self.gemini_key_entry.insert(0, self.config.get("gemini_key", ""))
        self.gemini_key_entry.pack(fill="x", padx=20)

        ctk.CTkLabel(
            card, text=self.tr("groq_key_label"), font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=20, pady=(16, 4))
        self.groq_key_entry = ctk.CTkEntry(
            card,
            placeholder_text="gsk_...",
            show="*",
            height=38,
            fg_color=BG_INPUT,
            border_color="#2e3646",
        )
        self.groq_key_entry.insert(0, self.config.get("groq_key", ""))
        self.groq_key_entry.pack(fill="x", padx=20)

        ctk.CTkLabel(card, text=self.tr("openai_key_label"), font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(16, 4))
        self.openai_key_entry = ctk.CTkEntry(card, placeholder_text="sk-...", show="*", height=38, fg_color=BG_INPUT, border_color="#2e3646")
        self.openai_key_entry.insert(0, self.config.get("openai_key", ""))
        self.openai_key_entry.pack(fill="x", padx=20)

        ctk.CTkLabel(card, text=self.tr("claude_key_label"), font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(16, 4))
        self.anthropic_key_entry = ctk.CTkEntry(card, placeholder_text="sk-ant-...", show="*", height=38, fg_color=BG_INPUT, border_color="#2e3646")
        self.anthropic_key_entry.insert(0, self.config.get("anthropic_key", ""))
        self.anthropic_key_entry.pack(fill="x", padx=20)

        self.speech_engine_label = ctk.CTkLabel(card, text="Ses motoru / Speech engine", font=("Segoe UI", 12, "bold"))
        self.speech_engine_label.pack(anchor="w", padx=20, pady=(24, 4))
        self.speech_engine_var = ctk.StringVar(value=self.config.get("speech_engine", "Piper (Local)"))
        self.speech_engine_menu = ctk.CTkOptionMenu(card, values=["Piper (Local)", "ElevenLabs", "Windows"], variable=self.speech_engine_var, fg_color=BG_INPUT, button_color=ACCENT, height=34)
        self.speech_engine_menu.pack(fill="x", padx=20, pady=(0, 6))
        ctk.CTkLabel(card, text=self.tr("tts_label"), font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=20, pady=(12, 4))
        ctk.CTkLabel(card, text=self.tr("elevenlabs_key"), font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(8, 4))
        self.elevenlabs_key_entry = ctk.CTkEntry(card, placeholder_text="xi-...", show="*", height=38, fg_color=BG_INPUT, border_color="#2e3646")
        self.elevenlabs_key_entry.insert(0, self.config.get("elevenlabs_key", ""))
        self.elevenlabs_key_entry.pack(fill="x", padx=20)
        self.elevenlabs_voice_entries = {}
        voice_language_labels = {"en": "English (EN)", "de": "Deutsch (DE)", "tr": "Türkçe (TR)"}
        for lang in ("en", "de", "tr"):
            ctk.CTkLabel(card, text=f"{voice_language_labels[lang]} — {self.tr('voice_id')}", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(12, 4))
            entry = ctk.CTkEntry(card, placeholder_text=f"{lang.upper()} Voice ID", height=38, fg_color=BG_INPUT, border_color="#2e3646")
            entry.insert(0, self.config.get(f"elevenlabs_voice_id_{lang}", ""))
            entry.pack(fill="x", padx=20, pady=(0, 7))
            self.elevenlabs_voice_entries[lang] = entry
        ctk.CTkButton(card, text=self.tr("test_voice"), height=36, fg_color=BG_CARD, hover_color="#2a3140", command=self._test_speech_output).pack(anchor="w", padx=20, pady=(10, 0))

        ctk.CTkLabel(card, text=self.tr("gemini_image"), font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(16, 4))
        self.gemini_image_model = ctk.CTkComboBox(card, values=["gemini-nano-banana-3", "gemini-nano-banana-2.1", "gemini-3.1-flash-image", "gemini-3-pro-image"], fg_color=BG_INPUT, border_color="#2e3646")
        self.gemini_image_model.set(self.config.get("gemini_image_model", "gemini-nano-banana-3"))
        self.gemini_image_model.pack(fill="x", padx=20)

        ctk.CTkButton(
            card,
            text=self.tr("save"),
            height=40,
            corner_radius=8,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            font=("Segoe UI", 13, "bold"),
            command=self._save_config,
        ).pack(anchor="w", padx=20, pady=20)
        self.save_settings_btn = card.winfo_children()[-1]

        return frame

    # ---------------------------------------------------------
    # YARDIMCILAR
    # ---------------------------------------------------------
    def switch_page(self, key):
        for k, page in self.pages.items():
            page.grid_forget()
        self.pages[key].grid(row=0, column=0, sticky="nsew")

        if key == "browser":
            self._initialize_embedded_browser()

        for k, btn in self.nav_buttons.items():
            btn.configure(
                fg_color=BG_CARD if k == key else "transparent",
                text_color=TEXT_PRIMARY if k == key else TEXT_MUTED,
            )
        self.logs_nav_button.configure(
            fg_color=BG_CARD if key == "logs" else "transparent",
            text_color=TEXT_PRIMARY if key == "logs" else TEXT_MUTED,
        )

    def _set_status(self, text, color):
        self.status_dot.configure(text=text, text_color=color)

    def log(self, text):
        now = datetime.datetime.now().strftime("%H:%M:%S")
        self.after(0, lambda: self._append_log(f"[{now}] {text}\n"))

    def _append_log(self, line):
        self.log_box.insert("end", line)
        self.log_box.see("end")


if __name__ == "__main__":
    app = AsurAgentApp()
    app.mainloop()
