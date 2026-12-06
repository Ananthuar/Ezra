# EZRA

**Knowledgeable Helper**

A personal AI assistant inspired by JARVIS, designed to be calm,
intelligent, respectful, and helpful.

Ezra aims to provide natural voice interaction, persistent memory,
device automation, and proactive assistance with a zero-cost
development approach.

## Current Features

- Cloud-based AI intelligence using Groq
- Optional local intelligence using Ollama
- Persistent memory using SQLite
- Natural British English voice
- Streaming audio playback
- Voice recognition using Whisper
- Adaptive microphone noise calibration
- Automatic speech and silence detection
- Continuous voice conversations
- Offline "Hey Ezra" wake-word detection
- Hands-free standby mode
- Indian English speech model
- Text-based interaction
- Online and offline intelligence switching

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Cloud intelligence | Groq |
| Local intelligence | Ollama |
| Memory | SQLite |
| Speech recognition | Whisper |
| Voice generation | Edge TTS |
| Audio playback | MPV |
| Voice activity detection | WebRTC VAD |
| Wake-word recognition | Vosk |
| Microphone input | SoundDevice |
| Backend framework | FastAPI (planned) |
| Target platforms | Linux and Android |

## Project Structure

```text
Project_Ezra/
├── assets/
│   ├── branding/
│   └── fonts/
├── backend/
│   ├── core/
│   │   ├── brain.py
│   │   └── personality.py
│   ├── memory/
│   │   └── database.py
│   ├── tools/
│   ├── voice/
│   │   ├── speaker.py
│   │   ├── listener.py
│   │   ├── conversation.py
│   │   ├── wakeword.py
│   │   └── standby.py
│   └── main.py
├── frontend/
├── models/
├── data/
├── docs/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Ananthuar/Ezra.git
cd Ezra
```

### 2. Install system dependencies (Arch Linux)

```bash
sudo pacman -S --needed python python-pip mpv portaudio wget unzip
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

For Fish shell:

```fish
source .venv/bin/activate.fish
```

For Bash:

```bash
source .venv/bin/activate
```

### 4. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

```bash
cp .env.example .env
chmod 600 .env
```

Open `.env` and configure:

```dotenv
GROQ_API_KEY=
AI_PROVIDER=groq
GROQ_MODEL=openai/gpt-oss-120b
OLLAMA_MODEL=ezra
```

Generate a free Groq API key at:

https://console.groq.com/keys

Add the key only to your local `.env` file.

### 6. Download the wake-word model

```bash
mkdir -p models data
cd models
wget https://alphacephei.com/vosk/models/vosk-model-small-en-in-0.4.zip
unzip vosk-model-small-en-in-0.4.zip
rm vosk-model-small-en-in-0.4.zip
cd ..
```

The downloaded model is excluded from Git version control.

### 7. Run Ezra

```bash
python -m backend.main
```

## Available Commands

| Command | Description |
|---|---|
| `/help` | Display available commands |
| `/status` | Display system information |
| `/listen` | Listen to a single voice command |
| `/voice` | Start continuous voice conversation |
| `/standby` | Enable hands-free wake-word mode |
| `/mute` | Disable voice output |
| `/unmute` | Enable voice output |
| `/remember TEXT` | Save information |
| `/memories` | Display saved memories |
| `/forget ID` | Delete a saved memory |
| `/clear` | Clear conversation history |
| `/online` | Switch to Groq intelligence |
| `/offline` | Switch to Ollama intelligence |
| `/exit` | Exit Ezra |
| `/bye` | Exit Ezra |

## Hands-Free Mode

Start Ezra and enter:

```text
/standby
```

Say:

> Hey Ezra

Ezra responds:

> Yes, sir?

You can now have a continuous voice conversation.

To return to standby, say:

- Stop listening
- Go to sleep
- Go to standby

Say "Hey Ezra" again to reactivate the assistant.

Press Ctrl+C to return to text mode.

## Offline Wake-Word Detection

Ezra uses the Vosk Indian English speech model with
grammar-constrained recognition.

The wake phrase is processed locally without transmitting
standby microphone audio to external services.

Recognition is restricted to the activation phrase with
unknown-speech handling and confidence filtering.

## Privacy and Security

- API keys are stored in a local `.env` file.
- Secrets and local memory databases are excluded from Git.
- Wake-word recognition runs locally.
- Online AI requests and relevant saved memories are sent to Groq.
- Recorded conversation audio is sent to Groq for transcription.
- Response text is sent to Microsoft's speech service for voice output.
- Local memory is stored using SQLite and is not encrypted.
- Ollama provides optional offline AI intelligence.
- Full offline voice interaction is not yet implemented.

Never commit API keys or other sensitive information.

## Development Roadmap

- [x] Assistant identity and branding
- [x] Cloud AI intelligence
- [x] Optional local AI intelligence
- [x] Persistent memory
- [x] Natural voice output
- [x] Speech recognition
- [x] Automatic silence detection
- [x] Continuous voice conversation
- [x] Streaming voice playback
- [x] Offline wake-word detection
- [x] Hands-free standby mode
- [ ] Malayalam speech recognition
- [ ] Malayalam voice output
- [ ] Automatic language switching
- [ ] Linux device automation
- [ ] Tool execution and permission management
- [ ] Proactive intelligence
- [ ] Background service
- [ ] Graphical user interface
- [ ] Android integration
- [ ] Cross-device synchronization
- [ ] Fully offline voice interaction

## Development Philosophy

Ezra is built around the following principles:

- Zero-cost development
- Privacy-conscious architecture
- Modular and maintainable code
- Natural human interaction
- User-controlled automation
- Multilingual accessibility

## Project Status

Actively under development.

Ezra currently operates as a terminal-based personal AI
assistant with voice interaction and hands-free activation.

Free external services may have usage limits or change
their availability.

---

**EZRA — Knowledgeable Helper**
