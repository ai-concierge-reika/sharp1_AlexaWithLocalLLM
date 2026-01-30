# Alexa x Local LLM Integration System

A voice assistant system that uses Amazon Echo as a hub and processes conversations with a local LLM (Ollama).

## Table of Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Requirements](#requirements)
- [Installation](#installation)
- [Ollama Setup](#ollama-setup)
- [Starting the Flask Server](#starting-the-flask-server)
- [External Access Setup (ngrok)](#external-access-setup-ngrok)
- [Alexa Developer Console Configuration](#alexa-developer-console-configuration)
- [Testing](#testing)
- [Home Assistant Integration](#home-assistant-integration)
- [Troubleshooting](#troubleshooting)
- [systemd Service Setup](#systemd-service-setup)
- [FAQ](#faq)

---

## Overview

This system provides the following features:

- **Voice Conversations**: Talk to a local LLM through Amazon Echo
- **IoT Device Control**: Control home appliances via Home Assistant integration
- **Privacy-Focused**: Data is processed locally, no external API required
- **Customizable**: Freely modify models and prompts

### Architecture

```
[Amazon Echo] <-> [Alexa Cloud] <-> [ngrok] <-> [Flask Server] <-> [Ollama (LLM)]
                                                      |
                                              [Home Assistant]
```

---

## System Architecture

### Project Structure

```
alexa_update/
├── alexa_skill_server.py      # Main server
├── config.py                   # Configuration file
├── requirements.txt            # Python dependencies
├── test_ollama.py             # Ollama test script
├── alexa_skill_schema.json    # Alexa skill interaction model
├── .env.example               # Environment variables template
├── .env                       # Environment variables (create yourself)
└── README.md                  # This file
```

---

## Requirements

### Hardware

- **Local PC**:
  - CPU: 4+ cores recommended
  - RAM: 16GB+ recommended (8GB minimum)
  - Storage: 10GB+ free space

- **Amazon Echo**: Any model (Echo Dot works)

### Software

- **OS**: Linux (Ubuntu 20.04+ / Debian 11+ recommended)
- **Python**: 3.8 or higher
- **Ollama**: Latest version
- **ngrok**: Latest version (or Cloudflare Tunnel)

---

## Installation

### 1. Clone the Repository

```bash
# Navigate to this directory
cd /path/to/alexa_update
```

### 2. Create Python Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
# Copy .env.example
cp .env.example .env

# Edit .env
nano .env  # or vim, code, etc.
```

**.env example**:

```env
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
OLLAMA_TIMEOUT=8
OLLAMA_MAX_TOKENS=150

FLASK_HOST=0.0.0.0
FLASK_PORT=5000
FLASK_DEBUG=False

LOG_LEVEL=INFO
```

---

## Ollama Setup

### 1. Install Ollama

```bash
# For Linux
curl -fsSL https://ollama.com/install.sh | sh

# Verify installation
ollama --version
```

### 2. Download a Model

**Recommended models** (choose one):

```bash
# Option 1: Llama 3.1 8B (balanced)
ollama pull llama3.1:8b

# Option 2: Gemma 2 9B (high accuracy)
ollama pull gemma2:9b
```

**Lighter models** (for lower-spec PCs):

```bash
# Llama 3.2 3B (lightweight)
ollama pull llama3.2:3b
```

### 3. Start Ollama Server

```bash
# Start in background
ollama serve &

# Or start in a separate terminal
ollama serve
```

### 4. Verify Operation

```bash
# Run test script
python test_ollama.py
```

**Success example**:

```
╔════════════════════════════════════════════════╗
║            Ollama Test Suite                   ║
╚════════════════════════════════════════════════╝

Configuration:
  Ollama URL: http://localhost:11434
  Model: llama3.1:8b
  Timeout: 8 seconds

==================================================
Starting Ollama Connection Test
==================================================
✓ Successfully connected to Ollama server
  URL: http://localhost:11434

==================================================
Checking Installed Models
==================================================
✓ 1 model(s) installed:

  - llama3.1:8b (4.66 GB)

✓ Configured model 'llama3.1:8b' found

==================================================
Q&A Test
==================================================

Test question: Hello. Please introduce yourself briefly.

Generating...

✓ Response successful (response time: 3.45s)

【AI Response】
--------------------------------------------------
Hello! I'm an AI assistant.
I can answer questions and help you out.
Nice to meet you.
--------------------------------------------------

✓ Response speed: Good (3.45s)

==================================================
Test Results Summary
==================================================
  Connection test: ✓ Success
  Model check: ✓ Success
  Q&A test: ✓ Success
  Conversation test: ✓ Success

==================================================
✓ All tests passed!
  Ready to start the Alexa skill server
==================================================
```

---

## Starting the Flask Server

### 1. Start the Server

```bash
# Activate virtual environment (if not already)
source venv/bin/activate

# Start server
python alexa_skill_server.py
```

**Startup log example**:

```
==================================================
Alexa Skill Server starting
==================================================
Ollama URL: http://localhost:11434
Model: llama3.1:8b
Port: 5000
==================================================
 * Serving Flask app 'alexa_skill_server'
 * Running on http://0.0.0.0:5000
```

### 2. Health Check

In another terminal:

```bash
curl http://localhost:5000/health
```

**Response example**:

```json
{
  "status": "healthy",
  "service": "Alexa Skill Server",
  "ollama_url": "http://localhost:11434",
  "model": "llama3.1:8b"
}
```

---

## External Access Setup (ngrok)

To allow Alexa Cloud to access your local server, expose it with ngrok.

### 1. Install ngrok

```bash
# For Linux
wget https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz
tar -xvzf ngrok-v3-stable-linux-amd64.tgz
sudo mv ngrok /usr/local/bin/

# Verify installation
ngrok version
```

### 2. Create ngrok Account and Set Token

1. Create account at [ngrok.com](https://ngrok.com/)
2. Get Authtoken from dashboard
3. Set the token:

```bash
ngrok config add-authtoken YOUR_AUTHTOKEN_HERE
```

### 3. Start ngrok

```bash
# Expose Flask server (port 5000)
ngrok http 5000
```

**Output example**:

```
ngrok

Session Status                online
Account                       your-account (Plan: Free)
Version                       3.3.0
Region                        Japan (jp)
Latency                       5ms
Web Interface                 http://127.0.0.1:4040
Forwarding                    https://abcd-1234-5678-90ab.ngrok-free.app -> http://localhost:5000

Connections                   ttl     opn     rt1     rt5     p50     p90
                              0       0       0.00    0.00    0.00    0.00
```

**Important**: Note the HTTPS URL in `Forwarding` (e.g., `https://abcd-1234-5678-90ab.ngrok-free.app`).

### 4. Verify ngrok

```bash
curl https://abcd-1234-5678-90ab.ngrok-free.app/health
```

---

## Alexa Developer Console Configuration

### 1. Access Alexa Developer Console

[https://developer.amazon.com/alexa/console/ask](https://developer.amazon.com/alexa/console/ask)

### 2. Create a Skill

1. Click **"Create Skill"**
2. Skill name: `My Assistant`
3. Primary locale: `English (US)` or your preferred locale
4. Skill type: `Custom`
5. Hosting method: `Provision your own`
6. Click **"Create Skill"**

### 3. Configure Interaction Model

1. Select **"JSON Editor"** from left menu
2. Copy all contents of `alexa_skill_schema.json`
3. Paste into editor
4. Click **"Save Model"** → **"Build Model"**

### 4. Configure Endpoint

1. Select **"Endpoint"** from left menu
2. Service endpoint type: **HTTPS**
3. Default Region: ngrok URL + `/alexa`
   ```
   https://abcd-1234-5678-90ab.ngrok-free.app/alexa
   ```
4. SSL certificate type: Select **"My development endpoint is a sub-domain of a domain that has a wildcard certificate"**
5. Click **"Save Endpoints"**

### 5. Test

1. Click **"Test"** tab at top
2. Set skill testing to **"Development"**
3. Try with voice or text:
   ```
   Open my assistant
   ```

---

## Testing

### 1. Console Testing

In Alexa Developer Console "Test" tab:

**Launch test**:
```
Open my assistant
→ "Hello. I'm your assistant. How can I help you?"
```

**Question test**:
```
What's the weather today?
→ LLM responds
```

**IoT control test**:
```
Turn on the light
→ "Turned living room light on. (Simulation)"
```

### 2. Testing on Real Device (Amazon Echo)

1. Set up Amazon Echo with the same account as Alexa app
2. Say "Alexa, open my assistant"
3. Enjoy the conversation

---

## Home Assistant Integration

### 1. Home Assistant Setup

Assumes Home Assistant is already installed.

### 2. Generate Long-Lived Access Token

1. Log in to Home Assistant
2. Click username at bottom left → **"Profile"**
3. Scroll down to **"Long-Lived Access Tokens"** section
4. Click **"Create Token"**
5. Token name: `Alexa Integration`
6. Copy the generated token

### 3. Update .env

```env
HOME_ASSISTANT_URL=http://192.168.1.100:8123  # Your Home Assistant URL
HOME_ASSISTANT_TOKEN=YOUR_LONG_LIVED_ACCESS_TOKEN_HERE
```

### 4. Configure Device Mapping

Edit `IOT_DEVICES` in `config.py`:

```python
IOT_DEVICES = {
    'light': {
        'entity_id': 'light.living_room',      # Actual entity ID
        'friendly_name': 'living room light'
    },
    'air conditioner': {
        'entity_id': 'climate.living_room_ac',
        'friendly_name': 'living room air conditioner'
    },
    # Add more devices...
}
```

### 5. Test

```
Alexa, open my assistant
→ Turn on the light
```

---

## Troubleshooting

### Problem 1: Cannot Connect to Ollama

**Symptom**:
```
✗ Cannot connect to Ollama server
```

**Solution**:
1. Check if Ollama is running:
   ```bash
   ps aux | grep ollama
   ```
2. If not running:
   ```bash
   ollama serve &
   ```

### Problem 2: Slow Response (Timeout)

**Symptom**:
```
✗ Response speed: Slow (9.23s)
  Close to Alexa's timeout (8s)
```

**Solution**:
1. Use a lighter model:
   ```bash
   ollama pull llama3.2:3b
   ```
2. Change model in `.env`:
   ```env
   OLLAMA_MODEL=llama3.2:3b
   ```

### Problem 3: ngrok URL Changes

**Symptom**:
ngrok URL changes after restart, Alexa skill stops working

**Solution 1**: Get a fixed domain with ngrok paid plan ($8/month~)

**Solution 2**: Use Cloudflare Tunnel (free)

```bash
# Install Cloudflare Tunnel
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb

# Authenticate
cloudflared tunnel login

# Create tunnel
cloudflared tunnel create alexa-llm

# Start tunnel
cloudflared tunnel --url http://localhost:5000
```

### Problem 4: Alexa Says "There's a Problem with the Skill"

**Symptom**:
Error message when invoking skill

**Check**:
1. Is ngrok running?
2. Is Flask server running?
3. Is endpoint URL correct?
4. Check logs in Alexa Developer Console

**Log check**:
- Alexa Developer Console → Test → Check JSON Input/Output
- Check Flask server logs

---

## systemd Service Setup

Configure the server to start automatically.

### 1. Create Service File

```bash
sudo nano /etc/systemd/system/alexa-llm.service
```

**Content**:

```ini
[Unit]
Description=Alexa Local LLM Integration Server
After=network.target

[Service]
Type=simple
User=YOUR_USERNAME
WorkingDirectory=/path/to/alexa_update
Environment="PATH=/path/to/alexa_update/venv/bin"
ExecStart=/path/to/alexa_update/venv/bin/python /path/to/alexa_update/alexa_skill_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Note**:
- Replace `YOUR_USERNAME` with actual username
- Replace `/path/to/alexa_update` with actual path

### 2. Enable and Start Service

```bash
# Reload services
sudo systemctl daemon-reload

# Enable service (auto-start)
sudo systemctl enable alexa-llm

# Start service
sudo systemctl start alexa-llm

# Check status
sudo systemctl status alexa-llm
```

### 3. Check Logs

```bash
# Show logs in real-time
sudo journalctl -u alexa-llm -f

# Show latest 100 lines
sudo journalctl -u alexa-llm -n 100
```

---

## FAQ

### Q1: Which model do you recommend?

**A**: Depends on your PC specs:

- **16GB+ RAM**: `llama3.1:8b` or `gemma2:9b`
- **8GB RAM**: `llama3.2:3b`
- **Need fast response**: `llama3.2:3b` or `phi3:mini`

### Q2: Alexa doesn't recognize my language

**A**:
- Check that Echo's language setting in Alexa app matches your skill locale
- Check that skill locale is correctly set

### Q3: Where is conversation history stored?

**A**:
Currently stored only in session memory. It's lost when the skill ends.
To persist, you need to add database storage (like SQLite).

### Q4: Can I use this with multiple Echos?

**A**:
Yes. All Echo devices linked to the same Amazon account can use this.

### Q5: Is internet connection required?

**A**:
- Required for Alexa Cloud communication
- LLM inference itself completes locally

---

## License

MIT License

---

## Support & Feedback

If you encounter issues or have suggestions, please create an Issue.

---

## Future Enhancements

- [ ] Persist conversation history (database)
- [ ] Multi-user identification
- [ ] Custom wake word
- [ ] Music playback integration
- [ ] Calendar & reminder features
- [ ] Weather API integration
- [ ] News retrieval feature
