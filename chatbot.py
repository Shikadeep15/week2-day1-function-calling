"""
Chatbot with Function Calling using OpenAI API.
"""
import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from tools import TOOLS, execute_tool

load_dotenv()


class FunctionCallingChatbot:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
        self.conversation_history = []
        self.system_prompt = """You are a helpful assistant with access to tools.
When users ask about the current time or date, use the get_current_time tool.
When users ask about weather in a city, use the get_weather tool.
For other questions, respond directly without using tools.
Always be friendly and concise in your responses."""

    def chat(self, user_message: str) -> dict:
        """
        Send a message and get a response, handling any tool calls.
        """
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        result = {
            "user_message": user_message,
            "tool_calls": [],
            "final_response": ""
        }

        # Build messages with system prompt
        messages = [{"role": "system", "content": self.system_prompt}] + self.conversation_history

        # Initial API call
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message

        # Process tool calls if any
        while assistant_message.tool_calls:
            # Add assistant message with tool calls to history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in assistant_message.tool_calls
                ]
            })

            # Process each tool call
            for tool_call in assistant_message.tool_calls:
                tool_name = tool_call.function.name
                tool_input = json.loads(tool_call.function.arguments)

                print(f"\n🔧 TOOL CALLED: {tool_name}")
                print(f"   Input: {json.dumps(tool_input, indent=2)}")

                # Execute the tool
                tool_result = execute_tool(tool_name, tool_input)

                print(f"   Result: {json.dumps(tool_result, indent=2)}")

                # Record tool call
                result["tool_calls"].append({
                    "tool": tool_name,
                    "input": tool_input,
                    "result": tool_result
                })

                # Add tool result to history
                self.conversation_history.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(tool_result)
                })

            # Continue the conversation with tool results
            messages = [{"role": "system", "content": self.system_prompt}] + self.conversation_history

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto"
            )

            assistant_message = response.choices[0].message

        # Extract final text response
        final_text = assistant_message.content or ""

        # Add assistant's final response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": final_text
        })

        result["final_response"] = final_text

        return result

    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []


def main():
    """Interactive CLI for the chatbot."""
    print("=" * 60)
    print("🤖 Function Calling Chatbot (OpenAI GPT-4)")
    print("=" * 60)
    print("Available tools: get_current_time, get_weather")
    print("Type 'quit' to exit, 'clear' to reset conversation")
    print("=" * 60)

    chatbot = FunctionCallingChatbot()

    while True:
        try:
            user_input = input("\n👤 You: ").strip()

            if not user_input:
                continue

            if user_input.lower() == 'quit':
                print("\nGoodbye! 👋")
                break

            if user_input.lower() == 'clear':
                chatbot.clear_history()
                print("\n🔄 Conversation cleared!")
                continue

            print("\n⏳ Thinking...")
            result = chatbot.chat(user_input)

            if result["tool_calls"]:
                print(f"\n📊 Tools used: {len(result['tool_calls'])}")
            else:
                print("\n📊 No tools used")

            print(f"\n🤖 Assistant: {result['final_response']}")

        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
