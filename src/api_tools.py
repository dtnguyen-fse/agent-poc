"""
API Tools for LangChain integration
Includes weather, news, and currency conversion APIs
"""
import requests
from langchain.tools import Tool
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

def get_weather(city: str) -> str:
    """Get current weather for a city using OpenWeatherMap (if API key provided) or wttr.in (fallback, no key required)"""
    # Try OpenWeatherMap first if API key is available
    openweather_api_key = os.getenv("OPENWEATHER_API_KEY")
    
    if openweather_api_key and openweather_api_key != "your_openweather_api_key_here":
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={openweather_api_key}&units=metric"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                temp = data['main']['temp']
                description = data['weather'][0]['description']
                humidity = data['main']['humidity']
                return f"Weather in {city}: {temp}°C, {description.title()}, Humidity: {humidity}%"
            # If API key is invalid, fall through to wttr.in fallback
        except Exception as e:
            # Fall through to wttr.in fallback
            pass
    
    # Fallback to wttr.in (no API key required)
    try:
        url = f"https://wttr.in/{city}?format=j1"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            current = data['current_condition'][0]
            return f"Weather in {city}: {current['temp_C']}°C, {current['weatherDesc'][0]['value']}, Humidity: {current['humidity']}%"
        else:
            return f"Error fetching weather for {city}: HTTP {response.status_code}"
    except Exception as e:
        return f"Error fetching weather: {str(e)}"

def get_news(topic: Optional[str] = None) -> str:
    """Get latest news headlines (using free NewsAPI via RSS-like endpoint)"""
    try:
        # Using a free news API endpoint
        if topic:
            url = f"https://newsapi.org/v2/everything?q={topic}&sortBy=publishedAt&pageSize=3&apiKey=demo"
        else:
            url = "https://newsapi.org/v2/top-headlines?country=us&pageSize=3&apiKey=demo"
        
        # Fallback to a free RSS-like endpoint if NewsAPI fails
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                articles = data.get('articles', [])[:3]
                if articles:
                    news_items = []
                    for article in articles:
                        title = article.get('title', 'No title')
                        news_items.append(f"- {title}")
                    return f"Latest news ({topic or 'general'}):\n" + "\n".join(news_items)
        except:
            pass
        
        # Fallback: Use a simple RSS endpoint
        return f"News API temporarily unavailable. Please try again later or use a specific news source."
    except Exception as e:
        return f"Error fetching news: {str(e)}"

def convert_currency(input_str: str) -> str:
    """Convert currency using exchangerate-api.io (free tier, no key required)
    Input format: 'amount|from_currency|to_currency' (e.g., '100|USD|EUR')
    """
    try:
        parts = input_str.split('|')
        if len(parts) != 3:
            return "Error: Invalid format. Use 'amount|from_currency|to_currency' (e.g., '100|USD|EUR')"
        
        amount = float(parts[0].strip())
        from_currency = parts[1].strip().upper()
        to_currency = parts[2].strip().upper()
        
        url = f"https://api.exchangerate-api.com/v4/latest/{from_currency}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            rate = data['rates'].get(to_currency)
            if rate:
                converted = amount * rate
                return f"{amount} {from_currency} = {converted:.2f} {to_currency} (Rate: {rate:.4f})"
            else:
                return f"Currency {to_currency} not found"
        else:
            return f"Error fetching exchange rate: HTTP {response.status_code}"
    except ValueError:
        return "Error: Invalid amount. Please provide a valid number."
    except Exception as e:
        return f"Error converting currency: {str(e)}"

def create_api_tools():
    """Create LangChain tools for API integrations"""
    tools = [
        Tool(
            name="GetWeather",
            func=get_weather,
            description="Get current weather for a city. Input should be the city name (e.g., 'New York', 'London')."
        ),
        Tool(
            name="GetNews",
            func=get_news,
            description="Get latest news headlines. Input can be a topic (e.g., 'technology', 'science') or empty for general news."
        ),
        Tool(
            name="ConvertCurrency",
            func=convert_currency,
            description="Convert currency from one to another. Input format: 'amount|from_currency|to_currency' (e.g., '100|USD|EUR')."
        )
    ]
    return tools

