# EZRA

### Knowledgeable Helper

Ezra is a personal AI assistant inspired by JARVIS,
designed to provide intelligent assistance, natural voice
interaction, persistent memory, and device automation.

Ezra is designed to be calm, wise, friendly, and respectful.

## Project Vision

Build a powerful personal AI assistant with a zero-cost
development approach, accessible from Linux and Android.

## Current Features

- Cloud AI intelligence powered by Groq
- Optional local intelligence through Ollama
- Persistent memory using SQLite
- Natural voice output using Edge TTS
- Speech recognition using Whisper
- WebRTC Voice Activity Detection
- Adaptive background noise detection
- Continuous hands-free conversation
- Text and voice interaction modes
- Command-line interface

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Cloud Intelligence | Groq |
| Local Intelligence | Ollama |
| Database | SQLite |
| Speech Recognition | Whisper |
| Text to Speech | Edge TTS |
| Voice Detection | WebRTC VAD |
| Audio Input | SoundDevice |
| Audio Playback | MPV |

## Project Structure

```text
Project_Ezra/
├── assets/
│   ├── branding/
│   └── fonts/
├── backend/
│   ├── core/
│   ├── memory/
│   ├── tools/
│   ├── voice/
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

### Prerequisites

- Python 3
- Git
- PortAudio
- MPV
- Groq API key
- Ollama (optional)

### Setup on Arch Linux

Install system dependencies:

```bash
sudo pacman -S --needed python git portaudio mpv
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment (Fish shell):

```fish
source .venv/bin/activate.fish
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Create the environment configuration:

```bash
cp .env.example .env
```

Add your Groq API key to the `.env` file.

### Run Ezra

```bash
python -m backend.main
```

## Available Commands

| Command | Description |
|---|---|
| /help | Display available commands |
| /status | Display system status |
| /listen | Record a single voice message |
| /voice | Start continuous voice mode |
| /mute | Disable voice output |
| /unmute | Enable voice output |
| /remember TEXT | Save a memory |
| /memories | Display saved memories |
| /forget ID | Delete a memory |
| /clear | Clear conversation history |
| /online | Select Groq intelligence |
| /offline | Select Ollama intelligence |
| /exit | Exit Ezra |

Say "Stop listening" to exit continuous voice mode.

## Development Roadmap

- [x] Identity and branding
- [x] Cloud AI integration
- [x] Local AI integration
- [x] Persistent memory
- [x] Natural voice output
- [x] Speech recognition
- [x] Automatic silence detection
- [x] Continuous voice conversation
- [ ] Voice latency optimization
- [ ] Wake-word detection
- [ ] Offline voice processing
- [ ] Laptop automation
- [ ] Proactive assistance
- [ ] Graphical user interface
- [ ] Android integration

## Privacy and Security

- API credentials are stored in a local environment file.
- Personal memories are stored in a local SQLite database.
- Online AI requests and speech recordings are processed by Groq.
- Online AI requests may include saved memories.
- Voice synthesis uses Microsoft's online speech service.
- Local intelligence is available through Ollama.
- Local intelligence mode does not currently make voice
  processing fully offline.

## Project Status

Ezra is currently under active development.

The project aims to use free tools and services.
Third-party services may impose usage limits.

---

**EZRA — Knowledgeable Helper**
