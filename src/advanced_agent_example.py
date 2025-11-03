"""
Advanced Hybrid Agent with API Integrations
Demonstrates complex tool usage with weather, news, and currency APIs
"""
import autogen
from langchain.tools import Tool
from langchain_ollama import ChatOllama
from dotenv import load_dotenv
import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api_tools import create_api_tools

load_dotenv()

# Ollama configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")

class LangChainToolWrapper:
    """Wrapper to use LangChain tools with AutoGen"""
    
    def __init__(self, tool: Tool):
        self.tool = tool
    
    def run(self, query: str = None, **kwargs) -> str:
        """Execute the tool - handles both string queries and keyword arguments"""
        # AutoGen may pass parameters as kwargs or as a single query string
        if query:
            return self.tool.run(query)
        elif kwargs:
            # For tools that expect specific parameter names
            if 'city' in kwargs:
                return self.tool.run(kwargs['city'])
            elif 'topic' in kwargs:
                return self.tool.run(kwargs.get('topic', ''))
            elif 'input_str' in kwargs:
                return self.tool.run(kwargs['input_str'])
            else:
                # Fallback: try using the first value
                return self.tool.run(str(list(kwargs.values())[0]) if kwargs else '')
        else:
            return self.tool.run('')

def create_advanced_agents():
    """Create AutoGen agents with advanced API tools"""
    
    # Initialize LangChain LLM with Ollama
    llm = ChatOllama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=0,
    )
    
    # Get API tools
    api_tools = create_api_tools()
    
    # Basic tools
    def get_current_time(query: str) -> str:
        """Get the current date and time"""
        from datetime import datetime
        return f"Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    
    def calculate(expression: str) -> str:
        """Evaluate a mathematical expression"""
        try:
            result = eval(expression)
            return f"Result: {result}"
        except Exception as e:
            return f"Error: {str(e)}"
    
    basic_tools = [
        Tool(name="GetCurrentTime", func=get_current_time, 
             description="Get the current date and time"),
        Tool(name="Calculator", func=calculate,
             description="Perform mathematical calculations")
    ]
    
    # Combine all tools
    all_tools = basic_tools + api_tools
    
    # Create function map for AutoGen with proper parameter handling
    def create_tool_wrapper(tool):
        """Create a wrapper that handles AutoGen's function calling parameters"""
        def wrapper(**kwargs):
            # AutoGen passes parameters as kwargs matching the function schema
            # Extract the 'query' parameter or use the first value
            query = kwargs.get('query', '')
            if not query and kwargs:
                # Fallback: use first non-empty value
                query = str(list(kwargs.values())[0]) if kwargs else ''
            return tool.run(query)
        return wrapper
    
    function_map = {
        tool.name: create_tool_wrapper(tool)
        for tool in all_tools
    }
    
    # Create AutoGen agents with Ollama configuration
    config_list = [{
        "model": OLLAMA_MODEL,
        "base_url": OLLAMA_BASE_URL,
        "api_type": "ollama",
    }]
    
    # Define functions for AutoGen
    functions = [
        {
            "name": "GetCurrentTime",
            "description": "Get the current date and time",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Query about time"
                    }
                },
                "required": ["query"]
            }
        },
        {
            "name": "Calculator",
            "description": "Perform mathematical calculations",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Mathematical expression to evaluate"
                    }
                },
                "required": ["expression"]
            }
        },
        {
            "name": "GetWeather",
            "description": "Get current weather for a city. Input should be the city name (e.g., 'New York', 'London').",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "City name"
                    }
                },
                "required": ["query"]
            }
        },
        {
            "name": "GetNews",
            "description": "Get latest news headlines. Input can be a topic (e.g., 'technology', 'science') or empty for general news.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "News topic (optional, can be empty)"
                    }
                },
                "required": []
            }
        },
        {
            "name": "ConvertCurrency",
            "description": "Convert currency from one to another. Input format: 'amount|from_currency|to_currency' (e.g., '100|USD|EUR').",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Currency conversion string in format 'amount|from_currency|to_currency'"
                    }
                },
                "required": ["query"]
            }
        }
    ]
    
    # Researcher agent with API tools
    researcher = autogen.AssistantAgent(
        name="researcher",
        llm_config={
            "config_list": config_list,
            "temperature": 0,
            "functions": functions
        },
        system_message="You are a helpful researcher with access to multiple tools including weather, news, and currency conversion APIs. Use functions when needed to gather information."
    )
    
    # User proxy with function execution
    user_proxy = autogen.UserProxyAgent(
        name="user_proxy",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=10,
        function_map=function_map,
        code_execution_config={
            "use_docker": False,
        },
    )
    
    return user_proxy, researcher

def run_advanced_example():
    """Run an advanced example using multiple API tools"""
    user_proxy, researcher = create_advanced_agents()
    
    task = """
    Please help me gather the following information:
    1. What's the current weather in San Francisco?
    2. Get the latest technology news headlines
    3. Convert 500 USD to CAD
    4. Based on the weather and news, provide a summary of what someone traveling to San Francisco should know
    """
    
    print("Advanced Hybrid Agent Task (API Integrations):")
    print("-" * 60)
    print(task)
    print("\n" + "=" * 60 + "\n")
    
    user_proxy.initiate_chat(
        researcher,
        message=task
    )

if __name__ == "__main__":
    run_advanced_example()

