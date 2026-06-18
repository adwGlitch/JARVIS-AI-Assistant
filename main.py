"""
main.py - Entry Point for JARVIS AI Assistant
Orchestrates: GUI ↔ Speech ↔ Commands ↔ AI Engine ↔ Logger
"""

import tkinter as tk
import threading

from gui      import JarvisGUI
from speech   import SpeechEngine, Microphone
from commands import process_command
from logger   import log_exchange, log_message, log_session_start
from ai_engine import GeminiEngine
from config   import load_config, save_config

WAKE_WORD = "hey jarvis"


class JarvisApp:
    """
    Main JARVIS application controller.
    All heavy work (AI calls, voice input) runs in daemon threads
    so the Tkinter event loop is never blocked.
    """

    def __init__(self):
        self.root = tk.Tk()

        # ── Speech subsystems ──
        self.speech = SpeechEngine()
        self.mic    = Microphone()

        # ── Load config & init AI ──
        cfg = load_config()
        self.ai = GeminiEngine(
            api_key   = cfg.get("gemini_api_key", ""),
            model_name= cfg.get("ai_model", "auto"),
        )

        # ── Build GUI ──
        self.gui = JarvisGUI(
            root               = self.root,
            on_send_callback   = self.handle_text_input,
            on_voice_callback  = self.handle_voice_input,
            on_settings_callback = self.open_settings,
            on_clear_callback  = self.clear_conversation,
        )

        # ── Session start ──
        log_session_start()

        # ── Post-splash tasks (after ~1.8 s for splash animation) ──
        self.root.after(2100, self._post_splash_init)

        # ── Window close ──
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ─── Post-splash Init ─────────────────────────────────────────────────────

    def _post_splash_init(self):
        """Run checks that need the main UI to be visible."""
        threading.Thread(target=self._check_mic, daemon=True).start()
        self._refresh_ai_badge()
        self._start_status_ticker()

        # Warn if no API key is set
        if not self.ai.is_ready:
            self.gui.display_system_message(
                "No Gemini API key found. "
                "Click ⚙ Settings to add your key and enable AI responses.\n"
                "Built-in commands (time, calculator, jokes, etc.) work offline."
            )

    def _start_status_ticker(self):
        """Refresh the AI status badge every second (shows quota countdown live)."""
        self._refresh_ai_badge()
        self.root.after(1000, self._start_status_ticker)

    def _check_mic(self):
        avail, msg = self.mic.check_availability()
        col = "#00FF88" if avail else "#FF5252"
        self.gui.set_mic_status(f"Mic: {msg}", col)

    def _refresh_ai_badge(self):
        self.gui.set_ai_status(self.ai.status_text, self.ai.is_ready)

    # ─── Settings ─────────────────────────────────────────────────────────────

    def open_settings(self):
        from settings_dialog import SettingsDialog
        dlg = SettingsDialog(self.root, current_config=load_config())
        self.root.wait_window(dlg.window)
        if dlg.saved:
            self._apply_config(dlg.result)

    def _apply_config(self, cfg: dict):
        self.ai.reinitialize(
            api_key   =cfg.get("gemini_api_key", ""),
            model_name=cfg.get("ai_model", "auto"),
        )
        self._refresh_ai_badge()
        if self.ai.is_ready:
            self.gui.display_system_message(
                f"Gemini AI connected ({self.ai.model_name}). "
                "You can now ask me anything!"
            )
        else:
            self.gui.display_system_message(
                f"AI offline: {self.ai.error_message}"
            )
        log_message("SYSTEM", f"Config updated. AI ready: {self.ai.is_ready}")

    # ─── Clear Conversation ────────────────────────────────────────────────────

    def clear_conversation(self):
        self.ai.reset_conversation()
        self.gui.clear_chat()
        self.gui.display_system_message("Conversation cleared. Starting fresh!")
        log_message("SYSTEM", "Conversation cleared by user.")

    # ─── Text Input ───────────────────────────────────────────────────────────

    def handle_text_input(self, raw: str):
        """Called from GUI send button / Enter key."""
        text = raw.strip()
        if not text: return

        # Strip wake word if typed
        low = text.lower()
        if low.startswith(WAKE_WORD):
            text = text[len(WAKE_WORD):].strip()
        if not text: return

        self.gui.display_user_message(text)
        threading.Thread(
            target=self._process, args=(text,), daemon=True
        ).start()

    # ─── Voice Input ──────────────────────────────────────────────────────────

    def handle_voice_input(self):
        """Called from GUI voice button."""
        def _worker():
            self.gui.set_listening(True)
            self.gui.set_input_enabled(False)

            success, result = self.mic.listen()

            self.gui.set_listening(False)
            self.gui.set_input_enabled(True)

            if success:
                text = result

                # Handle bare wake word
                if text.lower().strip() == WAKE_WORD:
                    self.gui.display_system_message("Wake word detected! How can I help?")
                    self.speech.speak("Yes? How can I help you?")
                    return

                # Strip wake word prefix
                if text.lower().startswith(WAKE_WORD):
                    text = text[len(WAKE_WORD):].strip()

                if text:
                    self.gui.display_user_message(text)
                    self._process(text)
            else:
                self.gui.display_system_message(f"Voice: {result}")
                log_message("SYSTEM", f"Voice input error: {result}")

        threading.Thread(target=_worker, daemon=True).start()

    # ─── Core Processor ───────────────────────────────────────────────────────

    def _process(self, text: str):
        """
        Route text through the command processor (and AI if needed),
        then display + speak the response.
        Runs in a background daemon thread.
        """
        try:
            # Show thinking indicator if AI is likely needed
            will_use_ai = self.ai.is_ready
            if will_use_ai:
                self.gui.show_thinking(True)
            else:
                self.gui.set_status("Processing...", "#FFC107")

            response, should_exit = process_command(text, ai_engine=self.ai)

            # Handle the clear-conversation sentinel
            if response == "__CLEAR_CONVERSATION__":
                self.clear_conversation()
                return

            # Hide thinking indicator
            if will_use_ai:
                self.gui.show_thinking(False)

            # Detect error responses from AI
            is_error = response.startswith("AI service unavailable")

            # Display
            if is_error:
                self.root.after(0, lambda: self.gui.display_jarvis_message(response, is_error=True))
            else:
                self.root.after(0, lambda: self.gui.display_jarvis_message(response))

            # Log the exchange
            log_exchange(text, response)

            # Speak aloud
            self.speech.speak(response)

            self.gui.set_status("System Ready")

            if should_exit:
                self.root.after(2800, self._on_close)

        except Exception as exc:
            self.gui.show_thinking(False)
            err = f"Internal error: {exc}"
            self.root.after(0, lambda: self.gui.display_jarvis_message(err, is_error=True))
            log_message("ERROR", str(exc))
            self.gui.set_status("Error — see chat", "#FF5252")

    # ─── Close ────────────────────────────────────────────────────────────────

    def _on_close(self):
        log_message("SYSTEM", "JARVIS session ended.")
        try:
            self.root.destroy()
        except Exception:
            pass

    def run(self):
        self.root.mainloop()


# ─── Entry Point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 52)
    print("  J.A.R.V.I.S  —  AI Personal Assistant")
    print("  Initializing systems...")
    print("=" * 52)
    app = JarvisApp()
    app.run()
    print("[JARVIS] Session ended. Goodbye!")
