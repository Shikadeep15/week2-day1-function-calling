"""
Tool definitions and implementations for the chatbot.
"""
from datetime import datetime
import random


# Tool definitions for OpenAI API
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time. Use this when the user asks about the current time, date, or what day it is.",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "Optional timezone (e.g., 'UTC', 'EST', 'PST'). Defaults to local time."
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a specified city. Use this when the user asks about weather conditions in a location.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The city name to get weather for (e.g., 'Tokyo', 'New York', 'London')"
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "Temperature unit. Defaults to celsius."
                    }
                },
                "required": ["city"]
            }
        }
    }
]


def get_current_time(timezone: str = None) -> dict:
    """
    Returns the current date and time.
    """
    now = datetime.now()

    result = {
        "current_time": now.strftime("%H:%M:%S"),
        "current_date": now.strftime("%Y-%m-%d"),
        "day_of_week": now.strftime("%A"),
        "timezone": timezone or "Local",
        "formatted": now.strftime("%A, %B %d, %Y at %I:%M %p")
    }

    return result


def get_weather(city: str, unit: str = "celsius") -> dict:
    """
    Returns mock weather data for a city.
    """
    weather_conditions = ["Sunny", "Partly Cloudy", "Cloudy", "Rainy", "Stormy", "Snowy", "Foggy", "Clear"]

    # Generate consistent but "random" data based on city name
    random.seed(hash(city.lower()) % 100)

    temp_c = random.randint(-5, 35)
    temp_f = int(temp_c * 9/5 + 32)

    condition = random.choice(weather_conditions)
    humidity = random.randint(30, 90)
    wind_speed = random.randint(0, 30)

    random.seed()

    result = {
        "city": city.title(),
        "temperature": temp_f if unit == "fahrenheit" else temp_c,
        "unit": "°F" if unit == "fahrenheit" else "°C",
        "condition": condition,
        "humidity": f"{humidity}%",
        "wind_speed": f"{wind_speed} km/h",
        "description": f"{condition} with a temperature of {temp_f if unit == 'fahrenheit' else temp_c}{'°F' if unit == 'fahrenheit' else '°C'}"
    }

    return result


def execute_tool(tool_name: str, tool_input: dict) -> dict:
    """
    Execute a tool by name with given input.
    """
    if tool_name == "get_current_time":
        return get_current_time(tool_input.get("timezone"))
    elif tool_name == "get_weather":
        return get_weather(
            city=tool_input.get("city", "Unknown"),
            unit=tool_input.get("unit", "celsius")
        )
    else:
        return {"error": f"Unknown tool: {tool_name}"}
