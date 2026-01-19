# Multi-Agent AI System 🤖

A production-ready multi-agent AI system built with LangChain, LangGraph, and Streamlit. Features intelligent orchestration of specialized AI agents for comprehensive question answering.

## 🌟 Features

- **Multi-Agent Collaboration**: 4 specialized AI agents working together
- **Real-Time Visualization**: Live progress tracking with animated UI
- **Web Search Integration**: DuckDuckGo search for up-to-date information
- **Smart Orchestration**: LangGraph-powered workflow management
- **Persistent Memory**: JSON-based session storage
- **Professional UI**: Modern Streamlit interface with metrics and analytics

## 🏗️ Architecture

```
User Query
    ↓
🤔 Planner Agent → Creates strategic execution plan
    ↓
🔍 Research Agent → Gathers information (web + LLM)
    ↓
📊 Analyst Agent → Synthesizes insights
    ↓
✅ Reviewer Agent → Quality control & decision
    ↓
Final Output + Memory Storage
```

## 📋 Prerequisites

- Python 3.8 or higher
- Groq API key (free at https://console.groq.com)
- Internet connection (for web search)

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Navigate to project directory
cd streamlit

# Create virtual environment
python -m venv env

# Activate virtual environment
# On Windows:
.\env\Scripts\activate
# On Linux/Mac:
source env/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Key

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_api_key_here
```

Get your free API key from: https://console.groq.com

### 3. Run the Application

```bash
streamlit run app.py
```

The app will open at: http://localhost:8501

## 📁 Project Structure

```
streamlit/
├── app.py                          # Main Streamlit application
├── config.py                       # Configuration settings
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment template
├── .gitignore                      # Git ignore rules
├── agents/
│   ├── planner.py                  # Strategic planning agent
│   ├── researcher_enhanced.py      # Research agent with web search
│   ├── analyst.py                  # Insight synthesis agent
│   └── reviewer.py                 # Quality control agent
├── memory/
│   └── agent_memory.py             # Session memory management
├── orchestrator/
│   └── multi_agent_orchestrator.py # LangGraph workflow
├── llm_utils_enhanced.py           # LLM interaction utilities
└── web_search.py                   # DuckDuckGo search integration
```

## ⚙️ Configuration

Edit `config.py` to customize:

```python
# LLM Settings
LLM_MODEL = "llama-3.1-70b-versatile"  # Choose your model
LLM_TEMPERATURE = 0.3                   # Creativity level (0-1)
MAX_TOKENS = 2000                       # Response length limit

# System Settings
MAX_ITERATIONS = 3                      # Research-review cycles
ENABLE_WEB_SEARCH = True               # Enable/disable web search
MOCK_MODE = False                       # Set True for testing without API
```

## 🎯 Usage Examples

### Example Queries:
- "What is quantum computing and how does it work?"
- "Explain the difference between AI and machine learning"
- "How do neural networks learn from data?"
- "What are the latest developments in renewable energy?"

### Features:
1. **Submit Query**: Enter your question and click "Start Analysis"
2. **Watch Progress**: See real-time agent execution with progress bar
3. **View Results**: Final answer with quality metrics
4. **Agent Details**: Click tabs to see individual agent outputs
5. **Session History**: Load and review previous queries

## 🔧 Advanced Configuration

### Use Mock Mode (No API Required)

Set in `config.py`:
```python
MOCK_MODE = True
```

### Disable Web Search

Set in `config.py`:
```python
ENABLE_WEB_SEARCH = False
```

### Change LLM Model

Available models:
- `llama-3.1-70b-versatile` - Best for complex reasoning
- `llama-3.1-8b-instant` - Faster, good for simple tasks
- `mixtral-8x7b-32768` - Balanced performance

## 📊 System Requirements

### Minimum:
- Python 3.8+
- 2GB RAM
- Internet connection

### Recommended:
- Python 3.10+
- 4GB RAM
- Stable internet for web search

## 🐛 Troubleshooting

### Issue: SSL/Network Errors
**Solution**: 
- Check firewall settings
- Try from different network
- Use `MOCK_MODE = True` for testing

### Issue: API Rate Limits
**Solution**:
- Groq free tier: 30 requests/minute
- Wait before retrying
- Consider upgrading API plan

### Issue: Slow Performance
**Solution**:
- Reduce `MAX_TOKENS` in config
- Disable web search if not needed
- Use faster model (8b-instant)

## 🔐 Security Notes

- Never commit `.env` file to version control
- Keep API keys secret
- Use environment variables in production
- Review `.gitignore` before pushing code

## 📦 Deployment

### Streamlit Cloud
1. Push to GitHub (without .env)
2. Deploy on https://streamlit.io/cloud
3. Add API key in Secrets management

### Local Server
```bash
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

## 🤝 Contributing

This is a learning project. Feel free to:
- Report bugs
- Suggest features
- Submit pull requests
- Share improvements

## 📝 License

MIT License - Free for personal and commercial use

## 🙏 Acknowledgments

Built with:
- **LangChain** - LLM framework
- **LangGraph** - Agent orchestration
- **Streamlit** - Web interface
- **Groq** - Fast LLM inference
- **DuckDuckGo** - Web search

## 📚 Learn More

- LangChain Docs: https://python.langchain.com/
- LangGraph Guide: https://langchain-ai.github.io/langgraph/
- Streamlit Docs: https://docs.streamlit.io/
- Groq Console: https://console.groq.com/

---

**Built with ❤️ for learning and exploration**

**Version**: 1.0.0  
**Status**: Production Ready ✅
