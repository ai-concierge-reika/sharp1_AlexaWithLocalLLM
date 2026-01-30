#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Alexa Skill Server
Provides voice assistant functionality integrated with local LLM (Ollama)
"""

import logging
import requests
import re
from flask import Flask, request, jsonify
from ask_sdk_core.skill_builder import SkillBuilder
from ask_sdk_core.dispatch_components import AbstractRequestHandler, AbstractExceptionHandler
from ask_sdk_core.utils import is_request_type, is_intent_name
from ask_sdk_core.handler_input import HandlerInput
from ask_sdk_model import Response
from ask_sdk_webservice_support.webservice_handler import WebserviceSkillHandler

from config import (
    OLLAMA_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT, OLLAMA_MAX_TOKENS, OLLAMA_SYSTEM_PROMPT,
    HOME_ASSISTANT_URL, HOME_ASSISTANT_TOKEN,
    FLASK_HOST, FLASK_PORT, FLASK_DEBUG,
    LOG_LEVEL, LOG_FORMAT,
    IOT_DEVICES, MAX_CONVERSATION_HISTORY
)

# ========================================
# Logging Configuration
# ========================================
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format=LOG_FORMAT
)
logger = logging.getLogger(__name__)

# ========================================
# Flask Application Initialization
# ========================================
app = Flask(__name__)

# ========================================
# Helper Functions
# ========================================

def call_local_llm(message, conversation_history=None):
    """
    Call local LLM (Ollama) and get response

    Args:
        message (str): User message
        conversation_history (list): Conversation history (optional)

    Returns:
        str: LLM response, or error message on failure
    """
    import time
    start_time = time.time()

    try:
        logger.info(f"LLM call started: {message}")

        # Build prompt with conversation history
        if conversation_history and len(conversation_history) > 0:
            # Use only the latest N entries
            recent_history = conversation_history[-MAX_CONVERSATION_HISTORY:]
            context = "\n".join([
                f"User: {h['user']}\nAssistant: {h['assistant']}"
                for h in recent_history
            ])
            full_prompt = f"{OLLAMA_SYSTEM_PROMPT}\n\n{context}\nUser: {message}\nAssistant: "
        else:
            full_prompt = f"{OLLAMA_SYSTEM_PROMPT}\n\nUser: {message}\nAssistant: "

        # Request to Ollama API
        logger.info(f"Calling Ollama (timeout={OLLAMA_TIMEOUT}s, max_tokens={OLLAMA_MAX_TOKENS})")
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3,  # Set low to speed up response
                    "num_predict": OLLAMA_MAX_TOKENS,
                    "num_ctx": 1024,  # Shorten context length for faster response
                    "top_p": 0.9,
                    "top_k": 40
                }
            },
            timeout=OLLAMA_TIMEOUT
        )

        if response.status_code == 200:
            data = response.json()
            logger.debug(f"Ollama RAW response: {data}")

            # First get the normal response
            answer = data.get('response', '').strip()

            # If response is empty and thinking field exists (e.g., Qwen3)
            if not answer and 'thinking' in data:
                thinking = data.get('thinking', '').strip()
                logger.warning(f"Response is empty, using thinking (length: {len(thinking)})")
                # Use only the first 1-2 sentences from thinking
                sentences = thinking.split('.')[:2]
                answer = '. '.join(sentences).strip()
                if answer and not answer.endswith('.'):
                    answer += '.'

            elapsed_time = time.time() - start_time
            logger.info(f"LLM response complete (time: {elapsed_time:.2f}s, length: {len(answer)} chars): {answer[:200] if answer else '(empty)'}")

            # If response is still empty
            if not answer:
                logger.error(f"Empty response from Ollama. Data: {data}")
                # Check done_reason
                if data.get('done_reason') == 'length':
                    return "Sorry, could you ask a shorter question?"
                return "Sorry, I couldn't respond properly."

            return answer
        else:
            error_msg = f"Error response from LLM: {response.status_code}"
            logger.error(error_msg)
            return "Sorry, failed to generate a response."

    except requests.exceptions.Timeout:
        elapsed_time = time.time() - start_time
        logger.error(f"LLM timeout (setting: {OLLAMA_TIMEOUT}s, elapsed: {elapsed_time:.2f}s)")
        return "Sorry, the response is taking too long."

    except requests.exceptions.ConnectionError:
        elapsed_time = time.time() - start_time
        logger.error(f"Cannot connect to LLM server (elapsed: {elapsed_time:.2f}s)")
        return "Sorry, cannot connect to the server."

    except Exception as e:
        elapsed_time = time.time() - start_time
        logger.error(f"LLM call error (elapsed: {elapsed_time:.2f}s): {e}", exc_info=True)
        return "Sorry, an error occurred."


def control_iot_device(command):
    """
    Control IoT device (Home Assistant integration)

    Args:
        command (str): Voice command (e.g., "turn on the light")

    Returns:
        str: Execution result message
    """
    try:
        logger.info(f"IoT command received: {command}")

        # Parse command
        device_name = None
        action = None

        # Detect device name
        for device in IOT_DEVICES.keys():
            if device in command:
                device_name = device
                break

        if not device_name:
            return "Which device do you want to control?"

        # Detect action
        if "つけて" in command or "オン" in command or "起動" in command or "turn on" in command or "on" in command:
            action = "turn_on"
        elif "消して" in command or "オフ" in command or "停止" in command or "turn off" in command or "off" in command:
            action = "turn_off"
        else:
            return f"What do you want to do with {device_name}?"

        device_info = IOT_DEVICES[device_name]
        entity_id = device_info['entity_id']
        friendly_name = device_info['friendly_name']

        # Placeholder response when Home Assistant is not configured
        if not HOME_ASSISTANT_TOKEN:
            logger.warning("Home Assistant is not configured (placeholder mode)")
            action_text = "on" if action == "turn_on" else "off"
            return f"Turned {friendly_name} {action_text}. (Simulation)"

        # Call Home Assistant API
        service = f"homeassistant/{action}"
        url = f"{HOME_ASSISTANT_URL}/api/services/{service}"

        headers = {
            "Authorization": f"Bearer {HOME_ASSISTANT_TOKEN}",
            "Content-Type": "application/json"
        }

        payload = {
            "entity_id": entity_id
        }

        response = requests.post(url, json=payload, headers=headers, timeout=5)

        if response.status_code in [200, 201]:
            action_text = "on" if action == "turn_on" else "off"
            logger.info(f"IoT control success: {entity_id} -> {action}")
            return f"Turned {friendly_name} {action_text}."
        else:
            logger.error(f"Home Assistant error: {response.status_code}")
            return f"Failed to control {friendly_name}."

    except Exception as e:
        logger.error(f"IoT control error: {e}", exc_info=True)
        return "An error occurred while controlling the device."


def is_iot_command(text):
    """
    Determine if text is an IoT command

    Args:
        text (str): User utterance

    Returns:
        bool: True if IoT command
    """
    iot_keywords = [
        "電気", "エアコン", "テレビ",
        "つけて", "消して", "オン", "オフ",
        "起動", "停止",
        "light", "air conditioner", "tv", "television",
        "turn on", "turn off", "on", "off"
    ]

    return any(keyword in text.lower() for keyword in iot_keywords)


# ========================================
# Alexa Request Handlers
# ========================================

class LaunchRequestHandler(AbstractRequestHandler):
    """Handler for skill launch"""

    def can_handle(self, handler_input):
        return is_request_type("LaunchRequest")(handler_input)

    def handle(self, handler_input):
        logger.info("=" * 80)
        logger.info("LaunchRequest - Skill launched")
        logger.info("=" * 80)
        speech_text = "Hello. I'm your assistant. How can I help you?"

        return (
            handler_input.response_builder
                .speak(speech_text)
                .ask(speech_text)
                .response
        )


class TalkIntentHandler(AbstractRequestHandler):
    """Handler for conversation intent"""

    def can_handle(self, handler_input):
        return is_intent_name("TalkIntent")(handler_input)

    def handle(self, handler_input):
        # Log entire request for debugging
        logger.info("=" * 80)
        logger.info("TalkIntent handler executed")
        logger.info("=" * 80)
        logger.info(f"Intent name: {handler_input.request_envelope.request.intent.name}")

        # Get query from slot
        slots = handler_input.request_envelope.request.intent.slots
        logger.info(f"All slot info: {slots}")

        query_slot = slots.get("query")
        logger.info(f"query slot: {query_slot}")

        if query_slot and query_slot.value:
            query = query_slot.value
            logger.info(f"[Success] User utterance (slot value): '{query}'")
        else:
            # Return generic response if slot is empty
            logger.warning("[Failed] Slot is empty. Using generic response.")
            logger.warning(f"Slot details: value={getattr(query_slot, 'value', None)}, resolutions={getattr(query_slot, 'resolutions', None)}")
            query = "Hello"  # Changed to default greeting

        # Get conversation history from session attributes
        session_attr = handler_input.attributes_manager.session_attributes
        conversation_history = session_attr.get('conversation_history', [])

        # Determine if it's an IoT command
        if is_iot_command(query):
            response_text = control_iot_device(query)
            logger.info(f"IoT response: {response_text}")
        else:
            # Generate response with LLM
            response_text = call_local_llm(query, conversation_history)
            logger.info(f"LLM final response (length: {len(response_text)} chars): {response_text}")

        # Check for empty response
        if not response_text or response_text.strip() == "":
            logger.error("Response is empty! Using default message")
            response_text = "Sorry, I couldn't generate a response."

        # Update conversation history
        conversation_history.append({
            'user': query,
            'assistant': response_text
        })

        # Limit history length
        if len(conversation_history) > MAX_CONVERSATION_HISTORY:
            conversation_history = conversation_history[-MAX_CONVERSATION_HISTORY:]

        session_attr['conversation_history'] = conversation_history

        return (
            handler_input.response_builder
                .speak(response_text)
                .ask("Is there anything else?")
                .response
        )


class HelpIntentHandler(AbstractRequestHandler):
    """Handler for help intent"""

    def can_handle(self, handler_input):
        return is_intent_name("AMAZON.HelpIntent")(handler_input)

    def handle(self, handler_input):
        logger.info("Help requested")
        speech_text = "With this skill, you can ask questions or control IoT devices. For example, try saying 'What's the weather today?' or 'Turn on the light'."

        return (
            handler_input.response_builder
                .speak(speech_text)
                .ask("Is there anything I can help you with?")
                .response
        )


class CancelOrStopIntentHandler(AbstractRequestHandler):
    """Handler for cancel and stop intents"""

    def can_handle(self, handler_input):
        return (is_intent_name("AMAZON.CancelIntent")(handler_input) or
                is_intent_name("AMAZON.StopIntent")(handler_input))

    def handle(self, handler_input):
        logger.info("Skill ended")
        speech_text = "Goodbye. Talk to me again anytime."

        return (
            handler_input.response_builder
                .speak(speech_text)
                .set_should_end_session(True)
                .response
        )


class SessionEndedRequestHandler(AbstractRequestHandler):
    """Handler for session end"""

    def can_handle(self, handler_input):
        return is_request_type("SessionEndedRequest")(handler_input)

    def handle(self, handler_input):
        logger.info("Session ended")
        return handler_input.response_builder.response


class AllExceptionHandler(AbstractExceptionHandler):
    """Handler for all exceptions"""

    def can_handle(self, handler_input, exception):
        return True

    def handle(self, handler_input, exception):
        logger.error(f"Exception occurred: {exception}", exc_info=True)
        speech_text = "Sorry, an error occurred. Please try again."

        return (
            handler_input.response_builder
                .speak(speech_text)
                .ask(speech_text)
                .response
        )


# ========================================
# Alexa Skill Builder
# ========================================

skill_builder = SkillBuilder()

# Register request handlers
skill_builder.add_request_handler(LaunchRequestHandler())
skill_builder.add_request_handler(TalkIntentHandler())
skill_builder.add_request_handler(HelpIntentHandler())
skill_builder.add_request_handler(CancelOrStopIntentHandler())
skill_builder.add_request_handler(SessionEndedRequestHandler())

# Register exception handler
skill_builder.add_exception_handler(AllExceptionHandler())

# Build skill
skill = skill_builder.create()

# Create webservice handler
skill_handler = WebserviceSkillHandler(
    skill=skill,
    verify_signature=False,  # Set False for development, True for production
    verify_timestamp=False   # Set False for development, True for production
)

# ========================================
# Flask Endpoints
# ========================================

@app.route('/alexa', methods=['POST'])
def alexa_endpoint():
    """Endpoint to handle requests from Alexa"""
    try:
        # Get request body
        request_body = request.get_data(as_text=True)

        # Log entire request
        logger.info("=" * 80)
        logger.info("Alexa request received")
        logger.info("=" * 80)
        logger.info(f"Request headers: {dict(request.headers)}")
        logger.info(f"Request body: {request_body}")
        logger.info("=" * 80)

        # Process request
        response = skill_handler.verify_request_and_dispatch(
            http_request_headers=request.headers,
            http_request_body=request_body
        )

        # Log response
        logger.info("=" * 80)
        logger.info("Alexa response sent")
        logger.info(f"Response: {response}")
        logger.info("=" * 80)

        return response

    except Exception as e:
        logger.error(f"Endpoint error: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Alexa Skill Server",
        "ollama_url": OLLAMA_URL,
        "model": OLLAMA_MODEL
    })


@app.route('/', methods=['GET'])
def index():
    """Root endpoint"""
    return jsonify({
        "service": "Alexa Local LLM Integration",
        "endpoints": {
            "/alexa": "Alexa skill endpoint (POST)",
            "/health": "Health check endpoint (GET)"
        }
    })


# ========================================
# Helper Function: Model Warmup
# ========================================

def warmup_model():
    """Pre-load model at server startup for faster responses"""
    try:
        logger.info("=" * 50)
        logger.info("Starting model warmup...")
        logger.info("=" * 50)

        import time
        start_time = time.time()

        # Load model with a simple test prompt
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": "Hello",
                "stream": False,
                "options": {
                    "temperature": 0.3,
                    "num_predict": 10,
                    "num_ctx": 512
                }
            },
            timeout=30  # 30 seconds for initial load
        )

        elapsed = time.time() - start_time

        if response.status_code == 200:
            logger.info(f"Model warmup successful! (time: {elapsed:.2f}s)")
            logger.info(f"Model '{OLLAMA_MODEL}' loaded into memory")
            logger.info("=" * 50)
            return True
        else:
            logger.warning(f"Model warmup failed: status code {response.status_code}")
            return False

    except requests.exceptions.Timeout:
        logger.error("Model warmup timed out (exceeded 30 seconds)")
        logger.error("Consider using a smaller model")
        return False

    except requests.exceptions.ConnectionError:
        logger.error("Cannot connect to Ollama server")
        logger.error("Please check if ollama serve is running")
        return False

    except Exception as e:
        logger.error(f"Model warmup error: {e}", exc_info=True)
        return False


# ========================================
# Main Execution
# ========================================

if __name__ == '__main__':
    logger.info("=" * 50)
    logger.info("Alexa Skill Server starting")
    logger.info("=" * 50)
    logger.info(f"Ollama URL: {OLLAMA_URL}")
    logger.info(f"Model: {OLLAMA_MODEL}")
    logger.info(f"Port: {FLASK_PORT}")
    logger.info("=" * 50)

    # Pre-load model (warmup)
    warmup_success = warmup_model()

    if not warmup_success:
        logger.warning("Model warmup failed, but starting server anyway")
        logger.warning("First request may be slow")

    logger.info("")
    logger.info("Starting server...")
    logger.info(f"Endpoint: http://{FLASK_HOST}:{FLASK_PORT}/alexa")
    logger.info("=" * 50)

    app.run(
        host=FLASK_HOST,
        port=FLASK_PORT,
        debug=FLASK_DEBUG
    )
