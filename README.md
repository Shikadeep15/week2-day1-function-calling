# Week 2 Day 1: Function Calling Chatbot

A chatbot that demonstrates **OpenAI Function Calling (Tools)** - the LLM automatically decides when to call functions based on user queries.

## Features

- **get_current_time** - Returns current date, time, and day of week
- **get_weather** - Returns mock weather data for any city
- **Smart Tool Selection** - LLM decides when to use tools vs respond directly
- **Web UI** - Interactive chat interface

## Demo

| Query | Tool Called | Response |
|-------|-------------|----------|
| "What time is it?" | ✅ `get_current_time` | Current time and date |
| "What's the weather in Tokyo?" | ✅ `get_weather` | Weather conditions |
| "Tell me a joke" | ❌ None | Direct response |

## Setup

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/week2-day1-function-calling.git
cd week2-day1-function-calling
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Key
Create a `.env` file:
```
OPENAI_API_KEY=your_openai_api_key_here
```

### 4. Run the chatbot

**Web UI:**
```bash
python app.py
```
Open http://localhost:5001

**CLI:**
```bash
python chatbot.py
```

## Project Structure

```
├── app.py           # Flask web server with chat UI
├── chatbot.py       # Core chatbot logic with function calling
├── tools.py         # Tool definitions and implementations
├── requirements.txt # Python dependencies
├── .env             # API key (not committed)
└── README.md        # This file
```

## How Function Calling Works

1. User sends a message
2. LLM analyzes the message and decides if a tool is needed
3. If tool needed: LLM calls the function and uses the result to respond
4. If no tool needed: LLM responds directly

```python
# Tool definition example
{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get weather for a city",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {"type": "string"}
            }
        }
    }
}
```

## Technologies

- **OpenAI GPT-4o** - LLM with function calling
- **Flask** - Web framework
- **Python** - Backend language

## License

MIT
