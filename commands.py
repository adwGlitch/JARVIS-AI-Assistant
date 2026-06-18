"""
commands.py - Smart Command Processing Module for JARVIS AI Assistant
Built-in commands handled locally (no internet needed for these):
  - Greetings, time/date, jokes, help, about
  - Open websites: Google, YouTube, ChatGPT, GitHub
  - Open apps: Calculator (Windows)
  - Search Google for a query
  - Basic arithmetic calculator
  - Weather stub (placeholder — extend with an API key)
  - AI fallback for everything else
"""

import webbrowser
import subprocess
import random
import re
import os
from datetime import datetime


# ─── Static Data ──────────────────────────────────────────────────────────────
JOKES = [
    "Why don't scientists trust atoms? Because they make up everything!",
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "I'm reading a book about anti-gravity. It's impossible to put down.",
    "Why did the scarecrow win an award? He was outstanding in his field.",
    "I used to hate facial hair, but then it grew on me.",
    "What do you call a factory that makes okay products? A satisfactory.",
    "Why don't skeletons fight each other? They don't have the guts.",
    "How do you organize a space party? You planet.",
    "Parallel lines have so much in common. It's a shame they'll never meet.",
    "Why do cows wear bells? Because their horns don't work.",
    "What do you call cheese that isn't yours? Nacho cheese.",
    "I told a joke about construction. I'm still working on it.",
    "Did you hear about the mathematician afraid of negative numbers? He'll stop at nothing to avoid them.",
    "Why can't you give Elsa a balloon? Because she'll let it go.",
    "I asked my dog what two minus two is. He said nothing.",
    "Why did the bicycle fall over? Because it was two-tired.",
    "I only know 25 letters of the alphabet. I don't know why.",
    "Why couldn't the leopard play hide and seek? Because he was always spotted.",
]

GREETINGS_INPUT = [
    "hello", "hi", "hey", "greetings", "good morning", "good afternoon",
    "good evening", "howdy", "what's up", "hey jarvis", "hello jarvis",
    "hi jarvis", "yo", "sup"
]

GREETINGS_RESPONSE = [
    "Hello! JARVIS online and ready. What can I help you with?",
    "Hi there! All systems operational. How may I assist?",
    "Greetings! I'm at your service. What do you need?",
    "Hey! Good to hear from you. What's on your mind?",
    "Hello, sir. How can I be of assistance today?",
]

HELP_TEXT = """Here is what I can do for you:

  Time & Date   — 'What time is it?' or 'What's today's date?'
  Open Websites — 'Open Google', 'Open YouTube', 'Open ChatGPT', 'Open GitHub'
  Search        — 'Search Google for Python tutorials'
  Calculator    — 'Calculate 25 + 10' or 'What is 144 / 12?'
  Calculator App— 'Open calculator'
  Jokes         — 'Tell me a joke'
  Greetings     — 'Hello' or 'Hi Jarvis'
  Clear Chat    — 'Clear conversation'
  Exit          — 'Exit', 'Quit', or 'Goodbye'
  AI Assistant  — Ask ANYTHING else! Powered by Google Gemini AI.
                  Examples: 'Explain machine learning', 'Write a Python function',
                  'Summarize the water cycle', 'What is the speed of light?'"""


# ─── Internal Helpers ──────────────────────────────────────────────────────────

def _time_greeting() -> str:
    h = datetime.now().hour
    return "Good morning" if h < 12 else "Good afternoon" if h < 17 else "Good evening"


def _safe_eval(expression: str) -> str:
    """Safely evaluate a basic arithmetic expression string."""
    # Normalise spoken-word operators
    expr = expression.lower()
    expr = expr.replace("plus", "+").replace("minus", "-")
    expr = expr.replace("times", "*").replace("multiplied by", "*")
    expr = expr.replace("divided by", "/").replace(" x ", "*")

    # Strip anything that isn't a valid arithmetic character
    cleaned = re.sub(r"[^0-9+\-*/().\s]", "", expr).strip()
    if not cleaned:
        return "I couldn't find a valid math expression. Try: 'calculate 25 + 10'."

    try:
        result = eval(cleaned, {"__builtins__": {}})  # noqa: S307
        if isinstance(result, float) and result == int(result):
            result = int(result)
        return f"The result of {cleaned} = {result}"
    except ZeroDivisionError:
        return "Division by zero is undefined."
    except SyntaxError:
        return f"I couldn't parse '{expression}'. Use a format like 'calculate 25 + 10'."
    except Exception as e:
        return f"Calculation error: {e}"


# ─── Main Command Processor ───────────────────────────────────────────────────

def process_command(user_input: str, ai_engine=None) -> tuple[str, bool]:
    """
    Process user input against built-in commands.
    Falls back to the AI engine for anything not recognised.

    Args:
        user_input (str): Raw text from the user.
        ai_engine:        Optional GeminiEngine. Used as fallback if provided.

    Returns:
        (response: str, should_exit: bool)
    """
    raw  = user_input.strip()
    text = raw.lower()

    # ── Exit ──────────────────────────────────────────────────────────────────
    if any(w in text for w in ["exit", "quit", "goodbye", "bye", "shut down", "shutdown"]):
        return f"{_time_greeting()}! It was a pleasure assisting you. Goodbye, sir.", True

    # ── Greetings ─────────────────────────────────────────────────────────────
    if any(g in text for g in GREETINGS_INPUT):
        return f"{_time_greeting()}! {random.choice(GREETINGS_RESPONSE)}", False

    # ── Time ──────────────────────────────────────────────────────────────────
    if any(p in text for p in ["what time", "current time", "time is it", "what's the time", "tell me the time"]):
        t = datetime.now().strftime("%I:%M %p")
        return f"The current time is {t}.", False

    # ── Date ──────────────────────────────────────────────────────────────────
    if any(p in text for p in ["what date", "today's date", "what day", "what is the date", "what's the date", "current date"]):
        d = datetime.now().strftime("%A, %B %d, %Y")
        return f"Today is {d}.", False

    # ── Search Google for <query> ──────────────────────────────────────────────
    search_match = re.search(r"search(?:\s+google)?\s+for\s+(.+)", text)
    if search_match:
        query = search_match.group(1).strip()
        url   = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(url)
        return f"Searching Google for '{query}'.", False

    # ── Open Google ───────────────────────────────────────────────────────────
    if re.search(r"\bopen\s+google\b|go to google|launch google", text):
        webbrowser.open("https://www.google.com")
        return "Opening Google.", False

    # ── Open YouTube ──────────────────────────────────────────────────────────
    if re.search(r"\bopen\s+youtube\b|go to youtube|launch youtube", text):
        webbrowser.open("https://www.youtube.com")
        return "Opening YouTube.", False

    # ── Open ChatGPT ──────────────────────────────────────────────────────────
    if re.search(r"\bopen\s+chatgpt\b|go to chatgpt|launch chatgpt", text):
        webbrowser.open("https://chat.openai.com")
        return "Opening ChatGPT.", False

    # ── Open GitHub ───────────────────────────────────────────────────────────
    if re.search(r"\bopen\s+github\b|go to github", text):
        webbrowser.open("https://www.github.com")
        return "Opening GitHub.", False

    # ── Open Calculator (Windows) ─────────────────────────────────────────────
    if re.search(r"\bopen\s+calc(ulator)?\b|launch\s+calc(ulator)?\b", text):
        try:
            subprocess.Popen("calc.exe", shell=True)
            return "Opening the calculator app.", False
        except Exception as e:
            return f"Could not open the calculator: {e}", False

    # ── Weather ───────────────────────────────────────────────────────────────
    if re.search(r"\bweather\b", text):
        # Placeholder — integrate OpenWeatherMap API key in config.py to enable
        city_match = re.search(r"weather\s+(?:in|for|at)\s+(.+)", text)
        city = city_match.group(1).strip().title() if city_match else "your location"
        return (
            f"I don't have a live weather API configured yet. "
            f"You can check the weather for {city} at https://weather.com or ask me to open Google."
        ), False

    # ── Arithmetic Calculator ─────────────────────────────────────────────────
    calc_match = re.search(
        r"(?:calculate|compute|what\s+is|what's|solve|find)\s+(.+)", text
    )
    if calc_match:
        return _safe_eval(calc_match.group(1)), False

    # Bare arithmetic like "25 + 10"
    if re.match(r"^\s*[\d\s()]+[\+\-\*/][\d\s()\+\-\*/\.]+\s*$", text):
        return _safe_eval(text), False

    # ── Jokes ─────────────────────────────────────────────────────────────────
    if any(p in text for p in ["joke", "make me laugh", "tell a joke", "funny", "humour", "humor"]):
        return f"😄 {random.choice(JOKES)}", False

    # ── Help ──────────────────────────────────────────────────────────────────
    if any(w in text for w in ["help", "what can you do", "commands", "features", "capabilities", "what do you do"]):
        return HELP_TEXT, False

    # ── About ─────────────────────────────────────────────────────────────────
    if any(p in text for p in ["who are you", "what are you", "your name", "tell me about yourself", "introduce yourself"]):
        return (
            "I am J.A.R.V.I.S — Just A Rather Very Intelligent System. "
            "I'm your personal AI desktop assistant, capable of answering questions, "
            "opening websites, performing calculations, and much more. Say 'help' to see all my capabilities."
        ), False

    # ── Clear conversation ─────────────────────────────────────────────────────
    if any(p in text for p in ["clear conversation", "clear chat", "reset conversation", "start over", "new conversation"]):
        # Signal to main.py to call clear_conversation()
        return "__CLEAR_CONVERSATION__", False

    # ── AI Fallback ───────────────────────────────────────────────────────────
    if ai_engine is not None and ai_engine.is_ready:
        success, response = ai_engine.chat(raw)
        return response, False

    # ── No AI configured ──────────────────────────────────────────────────────
    return (
        "I don't have a built-in answer for that. "
        "Add a Gemini API key via ⚙ Settings to enable AI-powered responses!"
    ), False
