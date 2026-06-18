"""
logger.py - Conversation Logging Module for JARVIS AI Assistant

Log format (logs/YYYY-MM-DD.txt):
  [HH:MM:SS]
  User: Hello
  Jarvis: Hi, how can I help you?

Also maintains a single rolling conversation_log.txt for easy access.
"""

import os
from datetime import datetime

DAILY_LOG_DIR = "logs"


def _ensure_log_dir():
    if not os.path.exists(DAILY_LOG_DIR):
        os.makedirs(DAILY_LOG_DIR)


def _daily_log_path() -> str:
    _ensure_log_dir()
    filename = datetime.now().strftime("%Y-%m-%d") + ".txt"
    return os.path.join(DAILY_LOG_DIR, filename)


def log_exchange(user_text: str, jarvis_text: str):
    """
    Log a complete user↔JARVIS exchange as a paired block.

    Format:
        [23:15:22]
        User: Hello
        Jarvis: Hi, how can I help you?

    Args:
        user_text  (str): The user's message.
        jarvis_text (str): JARVIS's response.
    """
    timestamp = datetime.now().strftime("%H:%M:%S")
    block = f"[{timestamp}]\nUser: {user_text}\nJarvis: {jarvis_text}\n\n"

    # Write to daily log
    try:
        with open(_daily_log_path(), "a", encoding="utf-8") as f:
            f.write(block)
    except IOError as e:
        print(f"[Logger] Daily log write failed: {e}")


def log_message(sender: str, message: str):
    """
    Log a single message line (for system/error events).
    Also appended to the daily log.

    Args:
        sender  (str): e.g. 'SYSTEM', 'ERROR'
        message (str): Event description.
    """
    timestamp = datetime.now().strftime("%H:%M:%S")
    line = f"[{timestamp}] [{sender}] {message}\n"
    try:
        with open(_daily_log_path(), "a", encoding="utf-8") as f:
            f.write(line)
    except IOError as e:
        print(f"[Logger] Log write failed: {e}")


def log_session_start():
    """Write a session-start separator to the daily log."""
    _ensure_log_dir()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    header = (
        "\n" + "=" * 56 + "\n"
        f"  JARVIS SESSION STARTED — {timestamp}\n"
        + "=" * 56 + "\n\n"
    )
    try:
        with open(_daily_log_path(), "a", encoding="utf-8") as f:
            f.write(header)
    except IOError as e:
        print(f"[Logger] Session header write failed: {e}")


def get_log_dir() -> str:
    """Return the absolute path to the daily logs directory."""
    return os.path.abspath(DAILY_LOG_DIR)
