"""
Hybrid approach: Using LangChain tools with AutoGen agents
"""
import autogen
from langchain.tools import Tool
from langchain_ollama import ChatOllama
from dotenv import load_dotenv
import os

load_dotenv()

# Ollama configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")

class LangChainToolWrapper:
    """Wrapper to use LangChain tools with AutoGen"""
    
    def __init__(self, tool: Tool):
        self.tool = tool
    
    def run(self, query: str) -> str:
        """Execute the tool"""
        return self.tool.run(query)

def create_hybrid_agents():
    """Create AutoGen agents with LangChain tools"""
    
    # Initialize LangChain LLM with Ollama
    llm = ChatOllama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=0,
    )
    
    # Define LangChain tools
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
    
    langchain_tools = [
        Tool(name="GetCurrentTime", func=get_current_time, 
             description="Get the current date and time"),
        Tool(name="Calculator", func=calculate,
             description="Perform mathematical calculations")
    ]
    
    # Create function map for AutoGen
    function_map = {
        tool.name: LangChainToolWrapper(tool).run 
        for tool in langchain_tools
    }
    
    # Create AutoGen agents with Ollama configuration
    # AutoGen supports Ollama directly
    config_list = [{
        "model": OLLAMA_MODEL,
        "base_url": OLLAMA_BASE_URL,
        "api_type": "ollama",
    }]
    
    # Researcher agent that can use LangChain tools
    researcher = autogen.AssistantAgent(
        name="researcher",
        llm_config={
            "config_list": config_list,
            "temperature": 0,
            "functions": [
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
                }
            ]
        },
        system_message="You are a helpful researcher with access to tools. Use functions when needed."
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

def run_hybrid_example():
    """Run a hybrid LangChain + AutoGen example"""
    user_proxy, researcher = create_hybrid_agents()
    
    task = """
    Please help me with the following:
    1. What time is it now?
    2. Calculate 15 * 23 + 45
    3. Based on the current time, calculate what time it will be 3 hours from now
    """
    
    print("Hybrid Agent Task (LangChain + AutoGen):")
    print("-" * 50)
    print(task)
    print("\n" + "=" * 50 + "\n")
    
    user_proxy.initiate_chat(
        researcher,
        message=task
    )

if __name__ == "__main__":
    run_hybrid_example()

