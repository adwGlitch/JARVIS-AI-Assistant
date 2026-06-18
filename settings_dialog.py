"""
settings_dialog.py - Settings Dialog for JARVIS AI Assistant
Provides a styled Toplevel window for:
  - Entering / updating the Gemini API key
  - Choosing the Gemini model variant
  - Testing the API connection
  - Saving settings to jarvis_config.json
"""

import tkinter as tk
from tkinter import messagebox
import threading
import webbrowser
from config import load_config, save_config

# ─── Colours (reuse JARVIS dark theme) ───────────────────────────────────────
C = {
    "bg":           "#0D1526",
    "bg_dark":      "#0A0E1A",
    "bg_input":     "#111827",
    "accent":       "#00D4FF",
    "accent_dim":   "#0099BB",
    "text":         "#E8F4FD",
    "text_muted":   "#7BA8C4",
    "success":      "#00FF88",
    "warning":      "#FFC107",
    "error":        "#FF5252",
    "border":       "#1A2A3A",
    "btn_primary":  "#006B8F",
    "btn_save":     "#005F3F",
    "btn_test":     "#4A3000",
    "btn_cancel":   "#3A1A1A",
}

MODELS = [
    ("auto",                       "Auto-detect  (Recommended — picks best available model)"),
    ("gemini-2.0-flash",           "Gemini 2.0 Flash     (Fast • Free tier)"),
    ("gemini-2.0-flash-lite",      "Gemini 2.0 Flash Lite (Lightest • Free tier)"),
    ("gemini-1.5-flash",           "Gemini 1.5 Flash     (Stable • Free tier)"),
    ("gemini-1.5-pro",             "Gemini 1.5 Pro       (Smarter • Higher quota cost)"),
]


class SettingsDialog:
    """
    Modal settings dialog for JARVIS API configuration.

    Usage:
        dialog = SettingsDialog(parent, current_config=load_config())
        parent.wait_window(dialog.window)
        if dialog.saved:
            apply(dialog.result)
    """

    def __init__(self, parent: tk.Tk, current_config: dict):
        self.parent = parent
        self.config = dict(current_config)  # work on a copy
        self.saved  = False
        self.result = {}

        self._build_window()

    # ─── Window ───────────────────────────────────────────────────────────────

    def _build_window(self):
        """Create and display the settings Toplevel window."""
        self.window = tk.Toplevel(self.parent)
        self.window.title("JARVIS — Settings")
        self.window.geometry("580x520")
        self.window.resizable(False, False)
        self.window.configure(bg=C["bg_dark"])
        self.window.grab_set()  # make modal
        self.window.focus_set()

        # Center over parent
        self.window.transient(self.parent)
        self.window.update_idletasks()
        px = self.parent.winfo_x() + (self.parent.winfo_width()  // 2) - 290
        py = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - 260
        self.window.geometry(f"+{px}+{py}")

        self._build_header()
        self._build_body()
        self._build_footer()

    def _build_header(self):
        """Top header bar."""
        hdr = tk.Frame(self.window, bg=C["bg"], height=56)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)

        tk.Label(
            hdr, text="⚙  Settings",
            font=("Consolas", 15, "bold"),
            bg=C["bg"], fg=C["accent"]
        ).pack(side=tk.LEFT, padx=18, pady=10)

        tk.Label(
            hdr, text="Configure AI & Preferences",
            font=("Consolas", 9),
            bg=C["bg"], fg=C["text_muted"]
        ).pack(side=tk.LEFT, padx=0, pady=18)

        tk.Frame(self.window, bg=C["accent_dim"], height=1).pack(fill=tk.X)

    def _build_body(self):
        """Main body with all settings fields."""
        body = tk.Frame(self.window, bg=C["bg_dark"], padx=28, pady=18)
        body.pack(fill=tk.BOTH, expand=True)

        # ── Section: Gemini AI ───────────────────────────────────────────────
        self._section_label(body, "🤖  Google Gemini AI")

        # Info box
        info_frame = tk.Frame(body, bg=C["bg"], bd=0, pady=8, padx=12)
        info_frame.pack(fill=tk.X, pady=(0, 12))

        info_text = (
            "JARVIS uses Google Gemini for AI-powered answers. "
            "Get a free API key from Google AI Studio — it takes under a minute."
        )
        tk.Label(
            info_frame, text=info_text,
            font=("Consolas", 9), bg=C["bg"], fg=C["text_muted"],
            wraplength=480, justify=tk.LEFT
        ).pack(side=tk.LEFT)

        get_key_btn = tk.Button(
            info_frame, text="Get Free Key ↗",
            font=("Consolas", 8, "bold"),
            bg=C["btn_primary"], fg=C["text"],
            relief=tk.FLAT, cursor="hand2", padx=8, pady=4,
            command=lambda: webbrowser.open("https://aistudio.google.com/apikey")
        )
        get_key_btn.pack(side=tk.RIGHT, padx=(8, 0))

        # API Key field
        self._field_label(body, "Gemini API Key")
        key_frame = tk.Frame(body, bg=C["border"], bd=1)
        key_frame.pack(fill=tk.X, pady=(2, 10))

        self._api_key_var = tk.StringVar(value=self.config.get("gemini_api_key", ""))
        self._key_entry = tk.Entry(
            key_frame,
            textvariable=self._api_key_var,
            font=("Consolas", 11),
            bg=C["bg_input"], fg=C["text"],
            insertbackground=C["accent"],
            relief=tk.FLAT, bd=8, show="•"
        )
        self._key_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Toggle show/hide key
        self._show_key = False
        toggle_btn = tk.Button(
            key_frame, text="👁",
            font=("Consolas", 11),
            bg=C["bg_input"], fg=C["text_muted"],
            relief=tk.FLAT, cursor="hand2", bd=0, padx=6,
            command=self._toggle_key_visibility
        )
        toggle_btn.pack(side=tk.RIGHT)
        self._toggle_btn = toggle_btn

        # ── Model Selection ──────────────────────────────────────────────────
        self._field_label(body, "AI Model")
        self._model_var = tk.StringVar(value=self.config.get("ai_model", "auto"))

        model_frame = tk.Frame(body, bg=C["bg_dark"])
        model_frame.pack(fill=tk.X, pady=(2, 14))

        for value, label in MODELS:
            rb = tk.Radiobutton(
                model_frame,
                text=label,
                variable=self._model_var,
                value=value,
                font=("Consolas", 9),
                bg=C["bg_dark"], fg=C["text"],
                selectcolor=C["bg"],
                activebackground=C["bg_dark"],
                activeforeground=C["accent"],
                cursor="hand2",
            )
            rb.pack(anchor=tk.W, pady=1)

        # ── Connection Test Status ───────────────────────────────────────────
        self._status_label = tk.Label(
            body, text="",
            font=("Consolas", 9),
            bg=C["bg_dark"], fg=C["text_muted"],
            wraplength=500, justify=tk.LEFT
        )
        self._status_label.pack(anchor=tk.W, pady=(4, 0))

    def _build_footer(self):
        """Bottom button bar."""
        tk.Frame(self.window, bg=C["border"], height=1).pack(fill=tk.X)

        footer = tk.Frame(self.window, bg=C["bg"], pady=12, padx=18)
        footer.pack(fill=tk.X, side=tk.BOTTOM)

        # Cancel
        tk.Button(
            footer, text="✕  Cancel",
            font=("Consolas", 10, "bold"),
            bg=C["btn_cancel"], fg=C["text"],
            relief=tk.FLAT, cursor="hand2", padx=14, pady=6,
            command=self.window.destroy
        ).pack(side=tk.LEFT)

        # Test Connection
        self._test_btn = tk.Button(
            footer, text="⚡  Test Connection",
            font=("Consolas", 10, "bold"),
            bg=C["btn_test"], fg=C["text"],
            relief=tk.FLAT, cursor="hand2", padx=14, pady=6,
            command=self._test_connection
        )
        self._test_btn.pack(side=tk.LEFT, padx=(10, 0))

        # Save
        tk.Button(
            footer, text="✔  Save & Apply",
            font=("Consolas", 10, "bold"),
            bg=C["btn_save"], fg=C["text"],
            activebackground=C["success"], activeforeground=C["bg_dark"],
            relief=tk.FLAT, cursor="hand2", padx=14, pady=6,
            command=self._save
        ).pack(side=tk.RIGHT)

    # ─── Helpers ──────────────────────────────────────────────────────────────

    def _section_label(self, parent, text: str):
        tk.Label(
            parent, text=text,
            font=("Consolas", 11, "bold"),
            bg=C["bg_dark"], fg=C["accent"]
        ).pack(anchor=tk.W, pady=(0, 8))

    def _field_label(self, parent, text: str):
        tk.Label(
            parent, text=text,
            font=("Consolas", 9),
            bg=C["bg_dark"], fg=C["text_muted"]
        ).pack(anchor=tk.W, pady=(0, 2))

    def _toggle_key_visibility(self):
        """Show or hide the API key characters."""
        self._show_key = not self._show_key
        self._key_entry.config(show="" if self._show_key else "•")
        self._toggle_btn.config(text="🙈" if self._show_key else "👁")

    def _set_status(self, text: str, color: str):
        """Update the status label in the dialog."""
        self._status_label.config(text=text, fg=color)

    # ─── Actions ──────────────────────────────────────────────────────────────

    def _test_connection(self):
        """Test the API key by making a lightweight request to Gemini."""
        api_key = self._api_key_var.get().strip()
        if not api_key:
            self._set_status("⚠ Please enter an API key first.", C["warning"])
            return

        self._test_btn.config(state=tk.DISABLED, text="⏳  Testing...")
        self._set_status("Connecting to Gemini API...", C["text_muted"])

        def _run_test():
            try:
                from google import genai
                from google.genai import types
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents="Reply with exactly: JARVIS_OK",
                )
                if response.text and response.text.strip():
                    self.window.after(0, lambda: self._set_status(
                        "✔ Connection successful! Gemini API key is valid.", C["success"]
                    ))
                else:
                    self.window.after(0, lambda: self._set_status(
                        "⚠ Connected, but got unexpected response. Key may still work.", C["warning"]
                    ))
            except Exception as e:
                err = str(e)
                if "API_KEY_INVALID" in err or "API key not valid" in err:
                    msg = "✕ Invalid API key. Please double-check and try again."
                elif "quota" in err.lower() or "RESOURCE_EXHAUSTED" in err:
                    msg = "⚠ Quota exceeded, but the key appears valid."
                else:
                    msg = f"✕ Error: {err[:100]}"
                self.window.after(0, lambda: self._set_status(msg, C["error"]))
            finally:
                self.window.after(0, lambda: self._test_btn.config(
                    state=tk.NORMAL, text="⚡  Test Connection"
                ))

        threading.Thread(target=_run_test, daemon=True).start()

    def _save(self):
        """Validate and save the current settings."""
        api_key   = self._api_key_var.get().strip()
        ai_model  = self._model_var.get()

        # Warn if saving with no key (user may want to clear it intentionally)
        if not api_key:
            confirm = messagebox.askyesno(
                "No API Key",
                "No API key entered. AI features will be disabled.\nSave anyway?",
                parent=self.window
            )
            if not confirm:
                return

        # Build updated config
        new_config = dict(self.config)
        new_config["gemini_api_key"] = api_key
        new_config["ai_model"]       = ai_model

        # Persist to file
        save_config(new_config)

        self.result = new_config
        self.saved  = True
        self.window.destroy()
