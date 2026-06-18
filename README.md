# 🤖 J.A.R.V.I.S — AI Personal Assistant

<div align="center">

[![Python Version](https://img.shields.counts/badge/python-3.10%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Google Gemini API](https://img.shields.io/badge/Gemini-AI--Model-orange.svg?logo=google-gemini&logoColor=white)](https://aistudio.google.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg?logo=windows&logoColor=blue)](https://www.microsoft.com/windows)

**Just A Rather Very Intelligent System**  
*A state-of-the-art Python desktop personal assistant inspired by Tony Stark's legendary AI.*

[Project Overview](#-project-overview) • [Key Features](#-key-features) • [Project Structure](#-project-structure) • [Installation](#%EF%B8%8F-installation-guide) • [Usage](#-usage-instructions) • [Technologies Used](#%EF%B8%8F-technologies-used)

</div>

---

## 📋 Project Overview

**JARVIS AI Assistant** is a complete, feature-rich desktop application built with Python. It delivers a modern, interactive AI assistant experience directly on your computer. Combining text and speech-to-text recognition with Google's Gemini API, JARVIS goes beyond simple keyword triggers to hold natural conversations, explain complex academic or programming concepts, and automate daily utility commands. 

The application is wrapped in a highly polished, responsive custom-themed dark GUI featuring live clocks, status badges, and animated micro-interactions that mirror the look and feel of Tony Stark's futuristic interface.

---

## ✨ Key Features

JARVIS is engineered with a modular Python architecture and includes the following capabilities:

### 🖥️ Modern User Interface & Experience
* **JARVIS-Themed Dark Mode**: A premium, custom-styled dark GUI inspired by iron-clad aesthetics.
* **Animated HUD Elements**: Features an interactive splash screen, pulse-effect listening visualizer, and dynamic thinking status updates.
* **Scrollable Chat Area**: Fluid, double-buffered chat container with custom-colored bubbles (User: Right, JARVIS: Left).
* **Live System Metrics**: Synchronized header clock and system availability status badges.

### 🎙️ Multi-Modal Input/Output Support
* **Dual Input Channels**: Type questions using your keyboard or click the microphone button to dictate commands.
* **Speech-to-Text Recognition**: Built-in microphone listening system utilizing advanced audio recognition algorithms.
* **Text-to-Speech Output**: JARVIS speaks answers back to you in real-time, utilizing cross-platform vocal synthesis with togglable support.
* **Voice Activation (Wake Word)**: Responds directly to hands-free voice commands prefixing **"Hey Jarvis"**.

### ⚙️ Google Gemini AI Integration
* **Intelligent Q&A**: Resolves general knowledge queries, writes code snippets, summarizes text, and debugs programs.
* **Model Auto-Detection**: Dynamically queries the Google GenAI SDK to discover and utilize the best available modern models (e.g., `gemini-2.0-flash`) automatically.
* **Context Preservation**: Maintains a light conversational memory buffer to enable natural multi-turn conversations.

### 🧠 Built-in Smart Commands (Offline Support)
* **Website Launcher**: Instantly launch Google, YouTube, ChatGPT, and GitHub in your default browser.
* **Time & Date Tracker**: Provides local time, timezone, and calendar date information on-demand.
* **Voice Calculator**: Solves basic mathematical arithmetic (e.g., *"Calculate 25 * 10 / 2"*).
* **Humor Engine**: Generates random witty programming and general-purpose jokes.
* **System Automation**: Clean exit, chat clearing, and local reset controls.

### 📝 Automated Logging & Diagnostics
* **Daily Conversation Logs**: Automatically writes timestamped records of every prompt and response to separate local daily log files.
* **Graceful Fallbacks & Offline Mode**: Seamless transition to local command parsing if the Gemini API or internet connection is lost.

---

## 🖼️ Screenshots Section

> [!NOTE]
> Below are placeholders for application screenshots. Replace these with actual images from your folder to enhance your portfolio or academic report.

### 1. Main Chat Interface
```
┌──────────────────────────────────────────────────────────────┐
│  ⚙ Settings  🗑 Clear              J.A.R.V.I.S   [11:15:02 PM]│
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────────────────┐                                  │
│  │ JARVIS: Good evening!  │                                  │
│  └────────────────────────┘                                  │
│                                   ┌────────────────────────┐ │
│                                   │ User: Open YouTube     │ │
│                                   └────────────────────────┘ │
│  ┌────────────────────────┐                                  │
│  │ JARVIS: Launching...   │                                  │
│  └────────────────────────┘                                  │
│                                                              │
├──────────────────────────────────────────────────────────────┤
│ 🎤 VOICE ║ Type your message here...                  ║ SEND │
├──────────────────────────────────────────────────────────────┤
│ ● System Ready         🤖 Gemini (gemini-2.0-flash)   🎤 Mic │
└──────────────────────────────────────────────────────────────┘
```

*Figure 1: JARVIS AI Chat Window & Status Indicators.*

---

## 🛠️ Installation Guide

### Prerequisites
Before setting up, ensure you have the following requirements met:
* **Python**: `3.10` or higher installed.
* **Operating System**: Windows 10/11 (fully supported; utility calculations integrate with local shell).
* **Hardware**: Working microphone and speaker systems.
* **Internet Connection**: Required for voice-to-text recognition and Gemini API calls.

### 1. Clone the Workspace
```bash
git clone https://github.com/your-username/jarvis-ai-assistant.git
cd jarvis-ai-assistant
```

### 2. Install Audio and Python Dependencies
First, ensure you have python pip packages updated:
```bash
pip install -r requirements.txt
```

> [!TIP]
> **PyAudio Installation on Windows:**  
> If `pip install pyaudio` fails due to compilation errors, you can run:
> ```bash
> pip install pipwin
> pipwin install pyaudio
> ```

### 3. Launching JARVIS
Run the main script to start the interface:
```bash
python main.py
```

---

## 🔑 Setting Up the Gemini AI Engine

To activate JARVIS's full intelligence capabilities, obtain a free API key:
1. Go to [Google AI Studio](https://aistudio.google.com/apikey).
2. Click **Create API Key** and copy your token.
3. Open the JARVIS interface, then click the **⚙ Settings** button in the header.
4. Paste your key in the **Gemini API Key** field.
5. Select **Auto-detect** (Recommended) or pick a preferred model.
6. Click **⚡ Test Connection** to verify.
7. Click **✔ Save & Apply** to restart the engine.

---

## 📂 Project Structure

The codebase is organized in a highly modular, clean design:

```markdown
jarvis/
├── main.py              # Central entry point; orchestrates subsystems
├── gui.py               # Tkinter GUI (custom frames, bubbles, widgets)
├── settings_dialog.py   # Modal dialogue to manage Gemini API credentials
├── ai_engine.py         # Google Gemini wrapper & model auto-detector
├── commands.py          # Offline parser for smart commands and calculator
├── speech.py            # SpeechRecognition wrapper & pyttsx3 voice engine
├── logger.py            # Log rotation and directory manager
├── config.py            # Persists user settings to JSON config
├── requirements.txt     # List of dependencies
├── jarvis_config.json   # Auto-generated runtime settings (saved API key)
└── logs/                # Directory containing daily text logs
    └── YYYY-MM-DD.txt   # File format for daily transcripts
```

---

## 💬 Usage Instructions & Commands

### Voice Commands
Activate voice command mode by clicking the **🎤 VOICE** button or by saying **"Hey Jarvis"** followed immediately by:
* *"Hey Jarvis, what time is it?"*
* *"Hey Jarvis, search YouTube for programming tutorials"*
* *"Hey Jarvis, explain machine learning"*

### Smart Commands Quick Reference
JARVIS checks your input against built-in rules before routing it to the AI. These work even when you are offline:

| Command Pattern | Action Performed | Example |
| :--- | :--- | :--- |
| **Hello / Hi** | Initiates greetings response | *"Hello Jarvis"* |
| **Time** | Fetches the current local time | *"What time is it?"* |
| **Date** | Outputs the day's date | *"What is today's date?"* |
| **Open Google** | Opens `google.com` in browser | *"Open Google"* |
| **Open YouTube** | Opens `youtube.com` in browser | *"Open YouTube"* |
| **Open ChatGPT** | Opens `chat.openai.com` in browser | *"Open ChatGPT"* |
| **Open GitHub** | Opens `github.com` in browser | *"Open GitHub"* |
| **Calculate [Math]** | Computes basic arithmetic calculations | *"Calculate 150 * 5 / 2"* |
| **Tell me a joke** | Tells a clean, short joke | *"Tell me a joke"* |
| **Clear / Reset** | Clears the chat bubble GUI | *"Clear conversation"* |
| **Exit / Goodbye** | Closes the application | *"Goodbye"* |

---

## ⚙️ Error Handling & Fallbacks

JARVIS is built to be resilient:
* **Connection Dropped**: If the internet or Gemini API drops, JARVIS automatically displays an amber status indicator and falls back to offline command parsing without crashing.
* **Quota Management**: When hitting Gemini API quota thresholds (e.g. 15 RPM), the engine enters a 65-second cooldown mode. It displays a live countdown timer in the status bar while keeping built-in commands fully operational.
* **Model Deprecation**: If the selected model is deprecated by Google, JARVIS queries the available models list, auto-recovers, and connects to a working modern model.

---

## 🛠️ Technologies Used

| Technology | Role | Description |
| :--- | :--- | :--- |
| **Python** | Runtime | Core programming language of the application |
| **Tkinter** | UI Framework | Desktop graphics, frames, custom widgets, styling |
| **SpeechRecognition** | Speech-to-Text | Captures microphone input and transcribes it |
| **PyAudio** | Hardware Bridge | Real-time audio stream wrapper |
| **pyttsx3** | Text-to-Speech | Offline vocal synthesis for assistant spoken replies |
| **Google Gemini API** | AI Model | Advanced natural language reasoning |
| **Datetime** | Core Library | Time parsing and daily logging timestamps |
| **Webbrowser** | Automation | Launches external browser tasks |
| **OS** | Environment | Paths, folder creation, config management |

---

## 🚀 Future Improvements

* [ ] Add custom voice selection (e.g., custom male/female accents).
* [ ] Support local LLMs via Ollama integration for complete offline conversational capability.
* [ ] Implement smart home automation commands (IoT triggers).
* [ ] Enhance the GUI with custom canvas graphics displaying dynamic HUD wave animations.

---

## 🤝 Contribution

Contributions are welcome! Please follow these steps to contribute:
1. Fork the repository.
2. Create your feature branch (`git checkout -b feature/AmazingFeature`).
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 👤 Author

Developed with ❤️ by **Your Name / Portfolio**
* **GitHub**: [@yourusername](https://github.com/yourusername)
* **LinkedIn**: [Your Profile](https://linkedin.com/in/yourprofile)
* **Email**: your.email@example.com

*Built with Python • Powered by Google Gemini AI*
