"""
speech.py - Speech Input/Output Module for JARVIS AI Assistant
Handles:
  - Text-to-Speech (TTS) using pyttsx3
  - Speech-to-Text (STT) using SpeechRecognition
"""

import pyttsx3
import speech_recognition as sr
import threading


class SpeechEngine:
    """
    Manages the text-to-speech engine (pyttsx3).
    Uses a separate thread for non-blocking speech output.
    """

    def __init__(self):
        """Initialize the TTS engine with JARVIS-like voice settings."""
        self._engine = None
        self._lock = threading.Lock()
        self._init_engine()

    def _init_engine(self):
        """Initialize and configure the pyttsx3 TTS engine."""
        try:
            self._engine = pyttsx3.init()
            # Set speech rate (words per minute) - slightly slower for clarity
            self._engine.setProperty("rate", 170)
            # Set volume (0.0 to 1.0)
            self._engine.setProperty("volume", 0.95)

            # Try to select a male voice for a JARVIS-like feel
            voices = self._engine.getProperty("voices")
            if voices:
                # Prefer a male (index 0 is typically male on Windows)
                for voice in voices:
                    if "david" in voice.name.lower() or "male" in voice.name.lower() or "zira" not in voice.name.lower():
                        self._engine.setProperty("voice", voice.id)
                        break
        except Exception as e:
            print(f"[SpeechEngine] TTS init error: {e}")
            self._engine = None

    def speak(self, text: str):
        """
        Speak the given text in a separate thread so it doesn't block the GUI.

        Args:
            text (str): The text to speak aloud.
        """
        if not self._engine:
            print(f"[SpeechEngine] TTS unavailable. Would say: {text}")
            return

        def _run():
            with self._lock:
                try:
                    self._engine.say(text)
                    self._engine.runAndWait()
                except Exception as e:
                    print(f"[SpeechEngine] TTS speak error: {e}")

        thread = threading.Thread(target=_run, daemon=True)
        thread.start()


class Microphone:
    """
    Manages speech-to-text conversion using SpeechRecognition.
    """

    def __init__(self):
        """Initialize the recognizer."""
        self.recognizer = sr.Recognizer()
        # Adjust energy threshold for ambient noise
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.energy_threshold = 300
        self.recognizer.pause_threshold = 0.8  # seconds of silence before stopping

    def listen(self, timeout: int = 7, phrase_time_limit: int = 10) -> tuple[bool, str]:
        """
        Listen through the microphone and return the recognized text.

        Args:
            timeout (int): Seconds to wait for speech to start.
            phrase_time_limit (int): Max seconds to listen per phrase.

        Returns:
            tuple: (success: bool, text_or_error_message: str)
        """
        try:
            with sr.Microphone() as source:
                # Brief ambient noise adjustment
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)

                # Capture audio
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )

            # Recognize using Google Speech Recognition (free, no API key needed)
            text = self.recognizer.recognize_google(audio)
            return True, text.strip()

        except sr.WaitTimeoutError:
            return False, "No speech detected. Please try again."
        except sr.UnknownValueError:
            return False, "Sorry, I could not understand that. Please speak clearly."
        except sr.RequestError as e:
            return False, f"Speech service unavailable (check internet connection): {e}"
        except OSError as e:
            return False, f"Microphone error: {e}. Please check your microphone connection."
        except Exception as e:
            return False, f"Unexpected error during voice input: {e}"

    def check_availability(self) -> tuple[bool, str]:
        """
        Check if a microphone is available on this system.

        Returns:
            tuple: (available: bool, message: str)
        """
        try:
            mics = sr.Microphone.list_microphone_names()
            if mics:
                return True, f"Microphone ready ({len(mics)} device(s) found)"
            else:
                return False, "No microphone detected on this system."
        except OSError as e:
            return False, f"Microphone check failed: {e}"
