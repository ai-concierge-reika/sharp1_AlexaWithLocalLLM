# -*- coding: utf-8 -*-
"""
Configuration File
Manages settings for Alexa and local LLM integration system
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ========================================
# Ollama (Local LLM) Settings
# ========================================
OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://localhost:11434')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'qwen3:8b')  # Fastest model available
OLLAMA_TIMEOUT = int(os.getenv('OLLAMA_TIMEOUT', '6'))  # Seconds (shorter than Alexa's 8s timeout)
OLLAMA_MAX_TOKENS = int(os.getenv('OLLAMA_MAX_TOKENS', '80'))  # Max response tokens (80 is enough for 1-2 sentences)

# LLM system prompt (generates concise answers for voice)
OLLAMA_SYSTEM_PROMPT = """You are a voice assistant. Answer concisely in 1-2 sentences. Only state facts, and say "I don't know" for things you're unsure about."""

# ========================================
# Home Assistant Settings
# ========================================
HOME_ASSISTANT_URL = os.getenv('HOME_ASSISTANT_URL', 'http://localhost:8123')
HOME_ASSISTANT_TOKEN = os.getenv('HOME_ASSISTANT_TOKEN', '')

# ========================================
# Flask Server Settings
# ========================================
FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
FLASK_PORT = int(os.getenv('FLASK_PORT', '5000'))
FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

# ========================================
# Alexa Skill Settings
# ========================================
ALEXA_SKILL_ID = os.getenv('ALEXA_SKILL_ID', '')  # Get from Alexa Developer Console

# ========================================
# Logging Settings
# ========================================
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# ========================================
# Security Settings
# ========================================
# Make sure to set SECRET_KEY in production
SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

# ========================================
# IoT Device Mapping
# ========================================
# Map Home Assistant entity IDs
IOT_DEVICES = {
    'light': {
        'entity_id': 'light.living_room',
        'friendly_name': 'living room light'
    },
    'air conditioner': {
        'entity_id': 'climate.living_room',
        'friendly_name': 'living room air conditioner'
    },
    'tv': {
        'entity_id': 'media_player.living_room_tv',
        'friendly_name': 'living room TV'
    }
}

# ========================================
# Conversation History Settings
# ========================================
MAX_CONVERSATION_HISTORY = int(os.getenv('MAX_CONVERSATION_HISTORY', '2'))  # Number of turns to keep (fewer for faster response)
