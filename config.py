"""
Configuration for Multi-Agent AI System
This file manages all settings including LLM configuration, API keys, and system parameters.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ==================== LLM Configuration ====================
# Groq API Configuration (Free tier available at https://console.groq.com)
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Model selection - Groq offers several free models:
# - llama-3.1-70b-versatile: Best for complex reasoning
# - llama-3.1-8b-instant: Faster, good for simple tasks
# - mixtral-8x7b-32768: Good balance of speed and quality
LLM_MODEL = "llama-3.1-70b-versatile"

# Temperature controls randomness (0.0 = deterministic, 1.0 = creative)
# Lower for factual tasks, higher for creative tasks
LLM_TEMPERATURE = 0.3

# Maximum tokens for response (controls response length)
MAX_TOKENS = 2000

# ==================== Agent Configuration ====================
# Maximum number of research-review loops before forcing output
MAX_ITERATIONS = 3

# ==================== Memory Configuration ====================
# Where to store conversation history and agent outputs
MEMORY_DIR = "memory"
MEMORY_FILE = "agent_memory.json"

# ==================== Streamlit Configuration ====================
APP_TITLE = "Multi-Agent AI System"
APP_ICON = "🤖"

# ==================== Mock Mode Configuration ====================
# Set to True to use simulated responses (no API needed)
MOCK_MODE = True  # Change to False when you have working API

# ==================== Research Configuration ====================
# Enable web search for Research Agent
ENABLE_WEB_SEARCH = True  # Set to False to use only LLM knowledge
MAX_SEARCH_RESULTS = 5  # Number of web results per query

# Validation: Check if API key is set
if not GROQ_API_KEY and not MOCK_MODE:
    print("⚠️ WARNING: GROQ_API_KEY not found in .env file!")
    print("Please create a .env file and add your Groq API key.")
    print("Get your free key at: https://console.groq.com")
elif MOCK_MODE:
    print("🎭 Running in MOCK MODE - using simulated responses")
