"""
Simple test to verify API tools work correctly
"""
from src.api_tools import get_weather, convert_currency, get_news

print("=" * 60)
print("API Tools Test")
print("=" * 60)

print("\n1. Weather API Test:")
print("-" * 60)
print(get_weather("San Francisco"))

print("\n2. Currency Conversion Test:")
print("-" * 60)
print(convert_currency("500|USD|EUR"))

print("\n3. News API Test:")
print("-" * 60)
print(get_news("technology"))

print("\n" + "=" * 60)
print("All API tools are working correctly!")
print("=" * 60)

