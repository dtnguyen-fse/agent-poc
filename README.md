# Hybrid AI Agent POC - LangChain + AutoGen

A proof-of-concept application demonstrating hybrid AI agents that combine LangChain's tool ecosystem with AutoGen's multi-agent collaboration capabilities.

## Setup

1. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Install and start Ollama:**

   ```bash
   # Install Ollama from https://ollama.ai
   # Start Ollama service (usually runs automatically)
   # Pull a model (e.g., mistral):
   ollama pull mistral
   ```

3. **Set up environment variables (optional):**

   ```bash
   # Create .env file if you want to customize:
   # OLLAMA_BASE_URL=http://localhost:11434  (default)
   # OLLAMA_MODEL=mistral  (default)
   # OPENWEATHER_API_KEY=your_api_key_here  (optional - for better weather data)
   ```

   **Getting OpenWeatherMap API Key (Optional):**

   - Visit https://openweathermap.org/api
   - Sign up for a free account
   - Navigate to API Keys section
   - Copy your API key and add it to your `.env` file as `OPENWEATHER_API_KEY=your_key_here`
   - Note: The weather API works without a key (uses wttr.in fallback), but OpenWeatherMap provides more reliable data

4. **Create necessary directories:**
   ```bash
   mkdir -p src coding
   ```

## Usage

### Run Basic Hybrid Agent

```bash
python src/hybrid_agent.py
```

### Run Advanced Agent with API Integrations

```bash
python src/advanced_agent_example.py
```

The advanced example demonstrates:

- Weather API integration (wttr.in)
- News API integration
- Currency conversion API (exchangerate-api.io)
- Multi-tool orchestration

## Architecture

This POC demonstrates a hybrid approach that combines:

- **LangChain**: Provides tool definitions and execution framework for time queries, mathematical calculations, and API integrations
- **AutoGen**: Enables multi-agent orchestration and conversation flow between agents
- **Bridge**: A wrapper class that maps LangChain tools to AutoGen's function calling interface

The hybrid agent uses LangChain tools (GetCurrentTime, Calculator, GetWeather, GetNews, ConvertCurrency) within an AutoGen multi-agent conversation, allowing agents to collaborate while leveraging LangChain's tool ecosystem.

## Features

- Basic tool integration (time queries, mathematical calculations)
- Advanced API integrations (weather, news, currency conversion)
- Multi-agent collaboration through AutoGen
- Function calling interface for seamless tool execution
- Tool chaining and multi-step workflows
