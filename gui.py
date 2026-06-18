"""
gui.py - JARVIS AI Assistant GUI
Complete dark-themed interface with:
  - Chat bubbles (user right / JARVIS left)
  - Animated splash screen
  - Animated listening & thinking indicators
  - Settings, Clear, and header controls
  - Microphone + AI status bar
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime
import threading

# ─── Colour Palette ───────────────────────────────────────────────────────────
BG_DARK    = "#090D18"   # main background
BG_PANEL   = "#0D1526"   # header / footer panels
BG_INPUT   = "#111827"   # input area
BG_UBUBBLE = "#0E2340"   # user message bubble
BG_JBUBBLE = "#0B1F10"   # JARVIS message bubble
BG_SBUBBLE = "#1A1200"   # system / info bubble
BG_EBUBBLE = "#1A0505"   # error bubble

ACCENT     = "#00D4FF"   # electric blue
ACCENT_DIM = "#0077AA"
GREEN      = "#4ADE80"   # JARVIS green
GREEN_DIM  = "#166534"
AMBER      = "#FFC107"
RED        = "#FF5252"

TXT_PRIMARY = "#E8F4FD"
TXT_MUTED   = "#4A6278"
TXT_USER    = "#7DD3FC"
TXT_JARVIS  = "#A7F3D0"
TXT_SYSTEM  = "#FDE68A"
TXT_ERROR   = "#FCA5A5"

ULABEL      = "#00D4FF"  # "You" label colour
JLABEL      = "#4ADE80"  # "JARVIS" label colour
SLABEL      = "#FFC107"
ELABEL      = "#FF5252"

# ─── Typography ──────────────────────────────────────────────────────────────
F_TITLE   = ("Consolas",   16, "bold")
F_LOGO    = ("Consolas",   13, "bold")
F_SUBLOGO = ("Consolas",   8)
F_BUBNAME = ("Segoe UI",    8,  "bold")
F_BUBMSG  = ("Segoe UI",   10)
F_BUBTS   = ("Segoe UI",    7)
F_INPUT   = ("Consolas",   11)
F_BTN     = ("Consolas",   10, "bold")
F_STATUS  = ("Consolas",    8)
F_CLOCK   = ("Consolas",    9)


# ─── Scrollable Chat Area ─────────────────────────────────────────────────────

class ChatScrollArea(tk.Frame):
    """Canvas-based scrollable chat container that holds MessageBubble widgets."""

    def __init__(self, parent, **kwargs):
        kwargs.setdefault("bg", BG_DARK)
        super().__init__(parent, **kwargs)
        self._bubbles: list = []
        self._build_scroll()

    def _build_scroll(self):
        self.canvas = tk.Canvas(
            self, bg=BG_DARK, highlightthickness=0, bd=0
        )
        self.vbar = tk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview,
            bg=BG_PANEL, troughcolor=BG_DARK, activebackground=ACCENT_DIM,
            width=7, relief=tk.FLAT, bd=0
        )
        self.canvas.configure(yscrollcommand=self.vbar.set)
        self.vbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.inner = tk.Frame(self.canvas, bg=BG_DARK)
        self._win_id = self.canvas.create_window(0, 0, anchor="nw", window=self.inner)

        self.inner.bind("<Configure>", self._sync_scroll)
        self.canvas.bind("<Configure>", self._sync_width)
        self.canvas.bind("<MouseWheel>", self._on_scroll)

    def _sync_scroll(self, event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _sync_width(self, event):
        self.canvas.itemconfig(self._win_id, width=event.width)
        # update wraplength of all existing bubbles
        max_w = max(200, int(event.width * 0.62) - 32)
        for b in self._bubbles:
            b.update_width(max_w)

    def _on_scroll(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def scroll_bottom(self):
        self.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.canvas.yview_moveto(1.0)

    def add_bubble(self, text: str, sender: str, timestamp: str = None) -> "MessageBubble":
        ts = timestamp or datetime.now().strftime("%H:%M:%S")
        initial_w = max(200, int(self.canvas.winfo_width() * 0.62) - 32)
        bubble = MessageBubble(self.inner, text=text, sender=sender,
                               timestamp=ts, max_width=initial_w)
        bubble.pack(fill=tk.X, padx=0, pady=0)
        self._bubbles.append(bubble)
        self.after(30, self.scroll_bottom)
        return bubble

    def clear(self):
        for w in self.inner.winfo_children():
            w.destroy()
        self._bubbles.clear()          # prevent update_width on destroyed widgets
        self.after(30, self.scroll_bottom)


# ─── Message Bubble ───────────────────────────────────────────────────────────

class MessageBubble(tk.Frame):
    """A single styled chat message bubble."""

    _STYLES = {
        "user":   {"bg": BG_UBUBBLE, "fg": TXT_USER,   "label": ULABEL,  "name": "You",    "align": "right"},
        "jarvis": {"bg": BG_JBUBBLE, "fg": TXT_JARVIS, "label": JLABEL,  "name": "JARVIS", "align": "left"},
        "system": {"bg": BG_SBUBBLE, "fg": TXT_SYSTEM, "label": SLABEL,  "name": "System", "align": "left"},
        "error":  {"bg": BG_EBUBBLE, "fg": TXT_ERROR,  "label": ELABEL,  "name": "Error",  "align": "left"},
    }

    def __init__(self, parent, text: str, sender: str,
                 timestamp: str = "", max_width: int = 450, **kwargs):
        kwargs.setdefault("bg", BG_DARK)
        super().__init__(parent, **kwargs)
        self._text_label = None
        self._construct_bubble(text, sender, timestamp, max_width)

    def _construct_bubble(self, text, sender, timestamp, max_width):
        style = self._STYLES.get(sender, self._STYLES["system"])
        is_user = (sender == "user")

        # ── Row: spacer + bubble ──────────────────────────────────────────
        row = tk.Frame(self, bg=BG_DARK)
        row.pack(fill=tk.X, padx=10, pady=(5, 0))

        if is_user:
            tk.Frame(row, bg=BG_DARK).pack(side=tk.LEFT, fill=tk.X, expand=True)

        BORDER_COLORS = {
            "user": "#0A4A7A", "jarvis": "#0A3A18",
            "system": "#3A2A00", "error": "#4A1010",
        }
        bubble = tk.Frame(
            row, bg=style["bg"], padx=12, pady=8,
            highlightthickness=1,
            highlightbackground=BORDER_COLORS.get(sender, BORDER_COLORS["system"])
        )
        bubble.pack(side=tk.LEFT if not is_user else tk.RIGHT)

        # sender name
        tk.Label(
            bubble, text=style["name"],
            font=F_BUBNAME, bg=style["bg"], fg=style["label"]
        ).pack(anchor=tk.E if is_user else tk.W)

        # message text
        self._text_label = tk.Label(
            bubble, text=text,
            font=F_BUBMSG, bg=style["bg"], fg=style["fg"],
            wraplength=max_width, justify=tk.LEFT, anchor="w"
        )
        self._text_label.pack(anchor=tk.W, pady=(2, 0))


        # ── Timestamp ────────────────────────────────────────────────────
        ts_row = tk.Frame(self, bg=BG_DARK)
        ts_row.pack(fill=tk.X, padx=14, pady=(1, 6))
        ts_lbl = tk.Label(ts_row, text=timestamp, font=F_BUBTS, bg=BG_DARK, fg=TXT_MUTED)
        if is_user:
            ts_lbl.pack(side=tk.RIGHT)
        else:
            ts_lbl.pack(side=tk.LEFT)

    def update_width(self, max_width: int):
        try:
            if self._text_label and self._text_label.winfo_exists():
                self._text_label.config(wraplength=max(180, min(max_width, 600)))
        except Exception:
            pass


# ─── Main JARVIS GUI ──────────────────────────────────────────────────────────

class JarvisGUI:
    """
    Root JARVIS GUI controller.
    All public methods are thread-safe (they schedule updates on the Tk main thread).
    """

    def __init__(self, root: tk.Tk, on_send_callback,
                 on_voice_callback, on_settings_callback=None,
                 on_clear_callback=None):
        self.root        = root
        self.on_send     = on_send_callback
        self.on_voice    = on_voice_callback
        self.on_settings = on_settings_callback
        self.on_clear    = on_clear_callback

        self._listening      = False
        self._thinking       = False
        self._anim_job       = None
        self._anim_frame     = 0
        self._thinking_msg   = None   # reference to the "thinking" bubble

        self._setup_window()
        self._build_splash()

    # ─── Window ──────────────────────────────────────────────────────────────

    def _setup_window(self):
        self.root.title("JARVIS AI Assistant")
        self.root.geometry("950x720")
        self.root.minsize(700, 560)
        self.root.configure(bg=BG_DARK)
        self.root.resizable(True, True)

    # ─── Splash Screen ───────────────────────────────────────────────────────

    def _build_splash(self):
        self._splash = tk.Frame(self.root, bg=BG_DARK)
        self._splash.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Decorative canvas (HUD rings)
        c = tk.Canvas(self._splash, bg=BG_DARK, highlightthickness=0, width=220, height=220)
        c.pack(pady=(80, 8))
        for r, col, w in [
            (100, ACCENT_DIM, 1), (88, ACCENT, 2),
            (72, ACCENT_DIM, 1), (60, BG_PANEL, 40), (55, ACCENT, 1)
        ]:
            x0, y0, x1, y1 = 110 - r, 110 - r, 110 + r, 110 + r
            c.create_oval(x0, y0, x1, y1, outline=col, width=w)
        c.create_text(110, 110, text="J", font=("Consolas", 42, "bold"), fill=ACCENT)

        tk.Label(self._splash, text="J.A.R.V.I.S",
                 font=("Consolas", 32, "bold"), bg=BG_DARK, fg=ACCENT).pack()
        tk.Label(self._splash, text="Just A Rather Very Intelligent System",
                 font=F_SUBLOGO, bg=BG_DARK, fg=TXT_MUTED).pack(pady=(3, 0))
        self._splash_status = tk.Label(self._splash, text="Initializing systems...",
                                       font=F_STATUS, bg=BG_DARK, fg=AMBER)
        self._splash_status.pack(pady=(18, 4))

        # Progress bar
        pb_bg = tk.Frame(self._splash, bg=TXT_MUTED, height=3, width=320)
        pb_bg.pack()
        self._splash_bar = tk.Frame(pb_bg, bg=ACCENT, height=3, width=0)
        self._splash_bar.place(x=0, y=0)

        self.root.after(120, lambda: self._animate_splash(0, pb_bg, 320))

    def _animate_splash(self, step, pb_bg, total):
        steps = 28
        if step <= steps:
            w = int((step / steps) * total)
            self._splash_bar.config(width=w)
            msgs = {7: "Loading speech engine...", 14: "Connecting AI...", 21: "Building interface..."}
            if step in msgs and hasattr(self, '_splash_status'):
                self._splash_status.config(text=msgs[step])
            self.root.after(45, lambda: self._animate_splash(step + 1, pb_bg, total))
        else:
            self.root.after(250, self._transition_to_main)

    def _transition_to_main(self):
        self._splash.destroy()
        self._build_main_ui()

    # ─── Main UI ─────────────────────────────────────────────────────────────

    def _build_main_ui(self):
        self._build_header()
        self._build_chat_area()
        self._build_input_bar()
        self._build_status_bar()
        self.root.after(150, self._show_welcome)

    def _build_header(self):
        hdr = tk.Frame(self.root, bg=BG_PANEL, height=58)
        hdr.pack(fill=tk.X, side=tk.TOP)
        hdr.pack_propagate(False)

        # Left: logo
        left = tk.Frame(hdr, bg=BG_PANEL)
        left.pack(side=tk.LEFT, padx=14)

        ic = tk.Canvas(left, bg=BG_PANEL, width=38, height=38, highlightthickness=0)
        ic.pack(side=tk.LEFT, padx=(0, 8))
        ic.create_oval(2, 2, 36, 36, outline=ACCENT, width=2)
        ic.create_oval(6, 6, 32, 32, outline=ACCENT_DIM, width=1)
        ic.create_text(19, 19, text="J", font=("Consolas", 13, "bold"), fill=ACCENT)

        titles = tk.Frame(left, bg=BG_PANEL)
        titles.pack(side=tk.LEFT)
        tk.Label(titles, text="J.A.R.V.I.S", font=F_LOGO,
                 bg=BG_PANEL, fg=ACCENT).pack(anchor=tk.W)
        tk.Label(titles, text="AI Personal Assistant", font=F_SUBLOGO,
                 bg=BG_PANEL, fg=TXT_MUTED).pack(anchor=tk.W)

        # Right: controls
        right = tk.Frame(hdr, bg=BG_PANEL)
        right.pack(side=tk.RIGHT, padx=10)

        for text, cmd, hover_col in [
            ("🗑", lambda: self.on_clear() if self.on_clear else None, RED),
            ("⚙", lambda: self.on_settings() if self.on_settings else None, ACCENT),
        ]:
            btn = tk.Button(right, text=text, font=("Segoe UI", 13),
                            bg=BG_PANEL, fg=TXT_MUTED,
                            activebackground=BG_INPUT, activeforeground=hover_col,
                            relief=tk.FLAT, cursor="hand2", padx=6, pady=2,
                            command=cmd)
            btn.pack(side=tk.LEFT, padx=3)
            _hover(btn, hover_col, TXT_MUTED)

        self._clock_lbl = tk.Label(right, text="", font=F_CLOCK,
                                    bg=BG_PANEL, fg=TXT_MUTED)
        self._clock_lbl.pack(side=tk.LEFT, padx=(10, 6))
        self._tick_clock()

        tk.Frame(self.root, bg=ACCENT_DIM, height=1).pack(fill=tk.X)

    def _build_chat_area(self):
        self.chat = ChatScrollArea(self.root, bg=BG_DARK)
        self.chat.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

    def _build_input_bar(self):
        tk.Frame(self.root, bg=ACCENT_DIM, height=1).pack(fill=tk.X)

        bar = tk.Frame(self.root, bg=BG_INPUT, pady=8)
        bar.pack(fill=tk.X, padx=8, pady=(0, 0))

        # Voice button
        self.voice_btn = tk.Button(
            bar, text="🎤  VOICE", font=F_BTN,
            bg="#5C2000", fg=TXT_PRIMARY,
            activebackground="#FF4500", activeforeground="white",
            relief=tk.FLAT, cursor="hand2", padx=10, pady=7,
            command=self._voice_clicked
        )
        self.voice_btn.pack(side=tk.LEFT, padx=(0, 8))
        _hover(self.voice_btn, "#FF4500", "#5C2000")

        # Text entry
        entry_wrap = tk.Frame(bar, bg=ACCENT_DIM, bd=0)
        entry_wrap.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.text_input = tk.Entry(
            entry_wrap, font=F_INPUT, bg=BG_INPUT, fg=TXT_PRIMARY,
            insertbackground=ACCENT, relief=tk.FLAT, bd=8
        )
        self.text_input.pack(fill=tk.X)
        self.text_input.bind("<Return>", lambda e: self._send_clicked())
        self.text_input.bind("<FocusIn>",  lambda e: entry_wrap.config(bg=ACCENT))
        self.text_input.bind("<FocusOut>", lambda e: entry_wrap.config(bg=ACCENT_DIM))
        self._set_placeholder()

        # Send button
        self.send_btn = tk.Button(
            bar, text="SEND  ➤", font=F_BTN,
            bg="#005577", fg=TXT_PRIMARY,
            activebackground=ACCENT, activeforeground=BG_DARK,
            relief=tk.FLAT, cursor="hand2", padx=10, pady=7,
            command=self._send_clicked
        )
        self.send_btn.pack(side=tk.RIGHT, padx=(8, 0))
        _hover(self.send_btn, ACCENT, "#005577")

    def _build_status_bar(self):
        tk.Frame(self.root, bg=BG_PANEL, height=1).pack(fill=tk.X)
        sb = tk.Frame(self.root, bg=BG_PANEL, height=26)
        sb.pack(fill=tk.X, side=tk.BOTTOM)
        sb.pack_propagate(False)

        # Status dot + label (left)
        left = tk.Frame(sb, bg=BG_PANEL)
        left.pack(side=tk.LEFT, padx=10)
        self._status_dot = tk.Label(left, text="●", font=("Consolas", 9),
                                     bg=BG_PANEL, fg=GREEN)
        self._status_dot.pack(side=tk.LEFT)
        self._status_lbl = tk.Label(left, text="  System Ready",
                                     font=F_STATUS, bg=BG_PANEL, fg=TXT_MUTED)
        self._status_lbl.pack(side=tk.LEFT)

        # AI badge (centre)
        self._ai_badge = tk.Label(sb, text="🤖  AI: Not configured",
                                   font=F_STATUS, bg=BG_PANEL, fg=TXT_MUTED)
        self._ai_badge.pack(side=tk.LEFT, padx=18)

        # Mic status (right)
        self._mic_lbl = tk.Label(sb, text="🎤  Mic: Checking...",
                                  font=F_STATUS, bg=BG_PANEL, fg=TXT_MUTED)
        self._mic_lbl.pack(side=tk.RIGHT, padx=10)

    # ─── Placeholder ─────────────────────────────────────────────────────────

    def _set_placeholder(self):
        PH = 'Type a message or press 🎤 for voice...'
        self.text_input.insert(0, PH)
        self.text_input.config(fg=TXT_MUTED)

        def _in(e):
            if self.text_input.get() == PH:
                self.text_input.delete(0, tk.END)
                self.text_input.config(fg=TXT_PRIMARY)

        def _out(e):
            if not self.text_input.get():
                self.text_input.insert(0, PH)
                self.text_input.config(fg=TXT_MUTED)

        self.text_input.bind("<FocusIn>",  lambda e: (_in(e), self.text_input.master.config(bg=ACCENT)))
        self.text_input.bind("<FocusOut>", lambda e: (_out(e), self.text_input.master.config(bg=ACCENT_DIM)))

    # ─── Clock ────────────────────────────────────────────────────────────────

    def _tick_clock(self):
        self._clock_lbl.config(text=datetime.now().strftime("%a %d %b  %I:%M:%S %p"))
        self.root.after(1000, self._tick_clock)

    # ─── Welcome Message ──────────────────────────────────────────────────────

    def _show_welcome(self):
        h = datetime.now().hour
        greet = "Good morning" if h < 12 else "Good afternoon" if h < 17 else "Good evening"
        welcome = (
            f"{greet}! I'm J.A.R.V.I.S — your personal AI assistant.\n\n"
            "You can type or speak to me. Try:\n"
            "  • 'What time is it?'\n"
            "  • 'Open YouTube'\n"
            "  • 'Calculate 144 / 12'\n"
            "  • 'Explain machine learning'\n"
            "  • 'Tell me a joke'\n"
            "  • Or just say 'help'!"
        )
        self.display_jarvis_message(welcome)

    # ─── Public: Display Messages ─────────────────────────────────────────────

    def display_user_message(self, text: str):
        """Add a user chat bubble (thread-safe)."""
        ts = datetime.now().strftime("%H:%M:%S")
        self.root.after(0, lambda: self.chat.add_bubble(text, "user", ts))

    def display_jarvis_message(self, text: str, is_error: bool = False):
        """Add a JARVIS chat bubble (thread-safe)."""
        ts     = datetime.now().strftime("%H:%M:%S")
        sender = "error" if is_error else "jarvis"
        self.root.after(0, lambda: self.chat.add_bubble(text, sender, ts))

    def display_system_message(self, text: str):
        """Add a system info bubble (thread-safe)."""
        ts = datetime.now().strftime("%H:%M:%S")
        self.root.after(0, lambda: self.chat.add_bubble(text, "system", ts))

    def clear_chat(self):
        """Clear all bubbles from the chat area (thread-safe)."""
        self.root.after(0, self.chat.clear)

    # ─── Public: Status Controls ──────────────────────────────────────────────

    def set_status(self, message: str, color: str = None):
        def _u():
            if not hasattr(self, '_status_lbl'): return
            self._status_lbl.config(text=f"  {message}", fg=color or TXT_MUTED)
        self.root.after(0, _u)

    def set_mic_status(self, message: str, color: str = None):
        def _u():
            if not hasattr(self, '_mic_lbl'): return
            self._mic_lbl.config(text=f"🎤  {message}", fg=color or TXT_MUTED)
        self.root.after(0, _u)

    def set_ai_status(self, status_text: str, is_ready: bool):
        def _u():
            if not hasattr(self, '_ai_badge'): return
            col = GREEN if is_ready else TXT_MUTED
            self._ai_badge.config(text=f"🤖  {status_text}", fg=col)
        self.root.after(0, _u)

    def set_input_enabled(self, enabled: bool):
        def _u():
            st = tk.NORMAL if enabled else tk.DISABLED
            self.text_input.config(state=st)
            self.send_btn.config(state=st)
        self.root.after(0, _u)

    # ─── Listening / Thinking Animations ─────────────────────────────────────

    def set_listening(self, active: bool):
        """Toggle the listening state visuals and animations."""
        self._listening = active

        def _u():
            if not hasattr(self, 'voice_btn'): return
            if active:
                self.voice_btn.config(text="⏺  LISTENING", bg="#CC2200")
                self._dot_color(RED)
                self.set_status("Listening...", AMBER)
                self.set_mic_status("Mic: Active 🔴", AMBER)
                self._start_dot_anim()
            else:
                self.voice_btn.config(text="🎤  VOICE", bg="#5C2000")
                self._dot_color(GREEN)
                self.set_status("System Ready")
                self.set_mic_status("Mic: Standby", TXT_MUTED)
                self._stop_anim()

        self.root.after(0, _u)

    def show_thinking(self, active: bool):
        """Show/hide the animated 'JARVIS is thinking...' system bubble."""
        if active:
            self._thinking = True
            ts = datetime.now().strftime("%H:%M:%S")
            self.root.after(0, lambda: setattr(
                self, '_thinking_msg',
                self.chat.add_bubble("Thinking...", "system", ts)
            ))
            self.set_status("Processing with AI...", AMBER)
        else:
            self._thinking = False
            # Remove the thinking bubble
            def _remove():
                if self._thinking_msg:
                    try:
                        self._thinking_msg.destroy()
                    except Exception:
                        pass
                    self._thinking_msg = None
                    self.chat.scroll_bottom()
            self.root.after(0, _remove)
            self.set_status("System Ready")

    def _dot_color(self, color: str):
        if hasattr(self, '_status_dot'):
            self._status_dot.config(fg=color)

    def _start_dot_anim(self):
        self._anim_frame = 0
        self._run_dot_anim()

    def _run_dot_anim(self):
        if not self._listening: return
        colors = [RED, "#FF6B35", "#FFA07A", "#FF6B35"]
        self._dot_color(colors[self._anim_frame % len(colors)])
        self._anim_frame += 1
        self._anim_job = self.root.after(280, self._run_dot_anim)

    def _stop_anim(self):
        if self._anim_job:
            self.root.after_cancel(self._anim_job)
            self._anim_job = None
        self._dot_color(GREEN)

    # ─── Button Handlers ──────────────────────────────────────────────────────

    def _send_clicked(self):
        PH = 'Type a message or press 🎤 for voice...'
        text = self.text_input.get().strip()
        if not text or text == PH: return
        self.text_input.delete(0, tk.END)
        self.on_send(text)

    def _voice_clicked(self):
        if self._listening: return
        self.on_voice()


# ─── Utility ──────────────────────────────────────────────────────────────────

def _hover(widget, on_color: str, off_color: str):
    """Attach hover-colour-change bindings to a widget."""
    widget.bind("<Enter>", lambda e: widget.config(fg=on_color))
    widget.bind("<Leave>", lambda e: widget.config(fg=off_color))
