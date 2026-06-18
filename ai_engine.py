"""
ai_engine.py - AI Integration Module for JARVIS AI Assistant
Uses the latest google-genai SDK with:
  - Automatic model detection (no hardcoded deprecated models)
  - Graceful offline fallback
  - Multi-turn conversation context
  - Quota-aware error handling (does NOT go permanently offline on rate limits)
  - Thread-safe API calls
"""

import re
import time
import threading

# ─── JARVIS Persona Prompt ────────────────────────────────────────────────────
JARVIS_SYSTEM_PROMPT = """You are J.A.R.V.I.S (Just A Rather Very Intelligent System), 
a sophisticated AI personal assistant inspired by Tony Stark's AI from the Iron Man universe.

Personality:
- Professional, intelligent, and subtly witty
- Concise but thorough when depth is needed  
- Never uses filler phrases like "Certainly!" "Of course!" "Sure!" or "Great question!"
- Occasionally uses "sir" for a classic JARVIS feel
- Warm and personable without being sycophantic

Response rules:
- Use plain text ONLY — no markdown bold (**text**), headers (##), or bullet symbols
- Keep simple answers to 1-3 sentences; elaborate only when genuinely needed
- For code questions: provide clean code with a brief plain-text explanation
- For math: show working steps clearly
- Never refuse reasonable questions
- If asked about real-time info (news, stock prices), clarify your knowledge cutoff

You are running as a Windows desktop assistant application."""

# ─── Model Priority List ──────────────────────────────────────────────────────
# Tried in order; first one found available wins
PREFERRED_MODELS = [
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-2.0-flash-exp",
    "gemini-2.5-flash-preview-05-20",
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest",
    "gemini-1.5-flash-002",
    "gemini-1.5-pro",
    "gemini-1.5-pro-latest",
    "gemini-pro",
]


class GeminiEngine:
    """
    Google Gemini AI engine with automatic model detection and offline fallback.
    Thread-safe for use from background worker threads.
    """

    def __init__(self, api_key: str, model_name: str = "auto"):
        self.api_key          = api_key.strip() if api_key else ""
        self._preferred_model = model_name         # "auto" = auto-detect
        self.model_name       = ""                 # resolved model after init
        self._client          = None
        self._chat            = None
        self._initialized     = False
        self._offline_mode    = not bool(self.api_key)
        self._error_message   = "" if self.api_key else "No API key configured."
        self._lock            = threading.Lock()
        self._quota_hit_time  = 0.0   # timestamp of last quota error
        self._quota_wait_sec  = 65    # seconds to wait after quota hit

        if self.api_key:
            self._initialize()

    # ─── Initialization ───────────────────────────────────────────────────────

    def _initialize(self):
        """Create the Gemini client, auto-detect the best model, start chat."""
        try:
            from google import genai
            from google.genai import types

            self._client = genai.Client(api_key=self.api_key)

            # Resolve which model to use
            if self._preferred_model in ("auto", ""):
                self.model_name = self._detect_best_model()
            else:
                self.model_name = self._preferred_model

            print(f"[AI Engine] Using model: {self.model_name}")

            # Start a persistent multi-turn chat session
            self._chat = self._client.chats.create(
                model=self.model_name,
                config=types.GenerateContentConfig(
                    system_instruction=JARVIS_SYSTEM_PROMPT,
                    temperature=0.75,
                    max_output_tokens=700,
                ),
            )

            self._initialized   = True
            self._offline_mode  = False
            self._error_message = ""
            print(f"[AI Engine] Initialized successfully.")

        except Exception as e:
            self._initialized  = False
            self._offline_mode = True
            self._error_message = self._friendly_error(str(e))
            self._client = None
            self._chat   = None
            print(f"[AI Engine] Initialization failed: {e}")

    def _detect_best_model(self) -> str:
        """
        Query the API for available models and choose the best one.
        Falls back to the first preferred model if detection fails.
        """
        try:
            available_names = set()
            for m in self._client.models.list():
                name = m.name
                # Strip the "models/" prefix that the API includes
                if name.startswith("models/"):
                    name = name[7:]
                if "gemini" in name.lower():
                    available_names.add(name)

            print(f"[AI Engine] Available models: {sorted(available_names)}")

            # Try each preferred model in priority order
            for preferred in PREFERRED_MODELS:
                if preferred in available_names:
                    print(f"[AI Engine] Selected model: {preferred}")
                    return preferred

            # Fallback: any flash model
            flash = [n for n in available_names if "flash" in n.lower()]
            if flash:
                return sorted(flash)[0]

            # Fallback: any available gemini model
            if available_names:
                return sorted(available_names)[0]

        except Exception as e:
            print(f"[AI Engine] Model detection failed: {e}")

        # Last resort — try the most likely supported model
        return "gemini-2.0-flash"

    # ─── Chat ─────────────────────────────────────────────────────────────────

    def chat(self, message: str) -> tuple[bool, str]:
        """
        Send a message and get a Gemini response. Thread-safe.

        Returns:
            (success: bool, response_or_error: str)
        """
        if self._offline_mode or not self._initialized:
            return False, (
                "AI service unavailable. Using offline assistant mode.\n"
                + self._error_message
            )

        # ── Quota cooldown check ──────────────────────────────────────────────
        if self._quota_hit_time > 0:
            elapsed  = time.time() - self._quota_hit_time
            remaining = int(self._quota_wait_sec - elapsed)
            if remaining > 0:
                return False, (
                    f"Quota limit reached. Please wait {remaining} second(s) before asking again.\n"
                    f"The Gemini free tier allows 15 requests per minute and 1,500 per day.\n"
                    f"Built-in commands (time, calculator, jokes, etc.) still work!"
                )
            else:
                # Cooldown expired — reset and retry
                self._quota_hit_time = 0.0
                print("[AI Engine] Quota cooldown expired — resuming.")

        with self._lock:
            try:
                response = self._chat.send_message(message)
                return True, self._clean(response.text.strip())

            except Exception as e:
                err = str(e)
                print(f"[AI Engine] Chat error: {err}")

                # ── Quota / Rate limit error (TEMPORARY — do NOT go offline) ──
                if any(k in err for k in ["RESOURCE_EXHAUSTED", "429", "quota"]):
                    self._quota_hit_time = time.time()
                    return False, (
                        "Quota limit reached. Please wait about 1 minute before asking again.\n"
                        "The Gemini free tier allows 15 requests per minute.\n"
                        "Built-in commands (time, calculator, jokes, etc.) still work!"
                    )

                # ── Model removed / not found → auto re-detect ───────────────
                if "not found" in err.lower() or "404" in err or "INVALID_ARGUMENT" in err:
                    print("[AI Engine] Model unavailable — re-detecting...")
                    old_model = self.model_name
                    self._preferred_model = "auto"
                    self._initialize()
                    if self._initialized and self.model_name != old_model:
                        try:
                            response = self._chat.send_message(message)
                            return True, self._clean(response.text.strip())
                        except Exception as e2:
                            err = str(e2)

                # ── Other fatal errors → go offline ──────────────────────────
                self._offline_mode  = True
                self._error_message = self._friendly_error(err)
                return False, (
                    "AI service unavailable. Using offline assistant mode.\n"
                    + self._error_message
                )

    # ─── Helpers ──────────────────────────────────────────────────────────────

    def _clean(self, text: str) -> str:
        """Strip markdown that looks poor in plain-text / TTS context."""
        text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)          # **bold**
        text = re.sub(r"\*(.*?)\*",     r"\1", text)          # *italic*
        text = re.sub(r"`{1,3}(.*?)`{1,3}", r"\1", text, flags=re.DOTALL)  # `code`
        text = re.sub(r"^#{1,6}\s+",   "",    text, flags=re.MULTILINE)    # ## Headers
        text = re.sub(r"\n{3,}",        "\n\n", text)
        return text.strip()

    def _friendly_error(self, error: str) -> str:
        """Convert raw API errors into user-readable messages."""
        e = error.lower()
        if "api_key_invalid" in e or "api key not valid" in e:
            return "Invalid API key. Check your key in ⚙ Settings."
        elif "resource_exhausted" in e or "quota" in e or "429" in e:
            # Quota errors are temporary — handled separately in chat()
            return "API quota exceeded. Please wait about 1 minute and try again."
        elif "not found" in e or "404" in e:
            return "Selected model not available. Try ⚙ Settings to change model."
        elif "network" in e or "connect" in e or "timeout" in e:
            return "Network error. Check your internet connection."
        elif "permission" in e or "403" in e:
            return "API permission denied. Check your API key access."
        else:
            return f"Error: {error[:100]}"

    def is_quota_cooling_down(self) -> bool:
        """Returns True if we're in a quota cooldown period."""
        if self._quota_hit_time == 0.0:
            return False
        return (time.time() - self._quota_hit_time) < self._quota_wait_sec

    def quota_seconds_remaining(self) -> int:
        """Returns seconds remaining in quota cooldown (0 if not cooling down)."""
        if self._quota_hit_time == 0.0:
            return 0
        remaining = int(self._quota_wait_sec - (time.time() - self._quota_hit_time))
        return max(0, remaining)

    # ─── Lifecycle ────────────────────────────────────────────────────────────

    def reinitialize(self, api_key: str, model_name: str = "auto"):
        """Re-init with new credentials (called after Settings dialog saves)."""
        self.api_key          = api_key.strip() if api_key else ""
        self._preferred_model = model_name
        self._client          = None
        self._chat            = None
        self._initialized     = False

        if self.api_key:
            self._offline_mode = False
            self._initialize()
        else:
            self._offline_mode  = True
            self._error_message = "No API key configured."

    def reset_conversation(self):
        """Start a fresh chat session, clearing conversation history."""
        if self._initialized and self._client:
            try:
                from google.genai import types
                self._chat = self._client.chats.create(
                    model=self.model_name,
                    config=types.GenerateContentConfig(
                        system_instruction=JARVIS_SYSTEM_PROMPT,
                        temperature=0.75,
                        max_output_tokens=700,
                    ),
                )
                print("[AI Engine] Conversation reset.")
            except Exception as e:
                print(f"[AI Engine] Reset failed: {e}")

    # ─── Properties ───────────────────────────────────────────────────────────

    @property
    def is_ready(self) -> bool:
        return self._initialized and not self._offline_mode

    @property
    def error_message(self) -> str:
        return self._error_message

    @property
    def status_text(self) -> str:
        if self.is_quota_cooling_down():
            secs = self.quota_seconds_remaining()
            return f"Quota cooldown — {secs}s remaining"
        elif self.is_ready:
            return f"Gemini ({self.model_name}) ✓"
        elif self.api_key:
            short = self._error_message[:45] if self._error_message else "unknown error"
            return f"AI Offline — {short}"
        else:
            return "AI: No API key — click ⚙ Settings"
