"""
Flask web API for the Function Calling Chatbot.
"""
import os
from flask import Flask, request, jsonify, render_template_string
from dotenv import load_dotenv
from chatbot import FunctionCallingChatbot

load_dotenv()

app = Flask(__name__)

# Store chatbot instances per session
chatbots = {}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Function Calling Chatbot</title>
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }
        h1 { color: #333; text-align: center; }
        .chat-container {
            background: white;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            padding: 20px;
            margin-bottom: 20px;
        }
        #messages {
            height: 400px;
            overflow-y: auto;
            border: 1px solid #ddd;
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 15px;
            background: #fafafa;
        }
        .message {
            margin: 10px 0;
            padding: 10px 15px;
            border-radius: 8px;
            max-width: 80%;
        }
        .user {
            background: #007bff;
            color: white;
            margin-left: auto;
            text-align: right;
        }
        .assistant {
            background: #e9ecef;
            color: #333;
        }
        .tool-call {
            background: #fff3cd;
            border: 1px solid #ffc107;
            padding: 8px 12px;
            border-radius: 6px;
            margin: 5px 0;
            font-size: 0.85em;
        }
        .tool-call strong { color: #856404; }
        .input-area {
            display: flex;
            gap: 10px;
        }
        input[type="text"] {
            flex: 1;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
        }
        button {
            padding: 12px 24px;
            background: #007bff;
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
        }
        button:hover { background: #0056b3; }
        .examples {
            margin-top: 20px;
            padding: 15px;
            background: #e7f3ff;
            border-radius: 8px;
        }
        .examples h3 { margin-top: 0; color: #0056b3; }
        .example-btn {
            background: #6c757d;
            margin: 5px;
            padding: 8px 12px;
            font-size: 14px;
        }
        .example-btn:hover { background: #5a6268; }
        .no-tools { color: #28a745; font-style: italic; }
    </style>
</head>
<body>
    <h1>🤖 Function Calling Chatbot</h1>

    <div class="chat-container">
        <div id="messages"></div>
        <div class="input-area">
            <input type="text" id="userInput" placeholder="Type your message..." onkeypress="if(event.key==='Enter')sendMessage()">
            <button onclick="sendMessage()">Send</button>
            <button onclick="clearChat()" style="background: #6c757d;">Clear</button>
        </div>
    </div>

    <div class="examples">
        <h3>📝 Try these examples:</h3>
        <button class="example-btn" onclick="setExample('What time is it?')">What time is it?</button>
        <button class="example-btn" onclick="setExample('What\\'s the weather in Tokyo?')">Weather in Tokyo</button>
        <button class="example-btn" onclick="setExample('What\\'s the weather in New York in fahrenheit?')">Weather in NYC (°F)</button>
        <button class="example-btn" onclick="setExample('Tell me a joke')">Tell me a joke</button>
        <button class="example-btn" onclick="setExample('What day is today?')">What day is today?</button>
    </div>

    <script>
        const sessionId = 'session_' + Math.random().toString(36).substr(2, 9);

        function addMessage(content, type, toolCalls = []) {
            const messages = document.getElementById('messages');

            if (type === 'user') {
                const div = document.createElement('div');
                div.className = 'message user';
                div.textContent = content;
                messages.appendChild(div);
            } else {
                if (toolCalls.length > 0) {
                    toolCalls.forEach(tc => {
                        const toolDiv = document.createElement('div');
                        toolDiv.className = 'tool-call';
                        toolDiv.innerHTML = '<strong>🔧 Tool Called: ' + tc.tool + '</strong><br>' +
                            '<b>Input:</b> ' + JSON.stringify(tc.input) + '<br>' +
                            '<b>Result:</b> ' + JSON.stringify(tc.result);
                        messages.appendChild(toolDiv);
                    });
                } else {
                    const noToolDiv = document.createElement('div');
                    noToolDiv.className = 'no-tools';
                    noToolDiv.textContent = '📊 No tools used';
                    messages.appendChild(noToolDiv);
                }

                const div = document.createElement('div');
                div.className = 'message assistant';
                div.textContent = content;
                messages.appendChild(div);
            }

            messages.scrollTop = messages.scrollHeight;
        }

        async function sendMessage() {
            const input = document.getElementById('userInput');
            const message = input.value.trim();
            if (!message) return;

            addMessage(message, 'user');
            input.value = '';

            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message, session_id: sessionId })
                });
                const data = await response.json();

                if (data.error) {
                    addMessage('Error: ' + data.error, 'assistant');
                } else {
                    addMessage(data.response, 'assistant', data.tool_calls || []);
                }
            } catch (error) {
                addMessage('Error: ' + error.message, 'assistant');
            }
        }

        function setExample(text) {
            document.getElementById('userInput').value = text;
            document.getElementById('userInput').focus();
        }

        async function clearChat() {
            document.getElementById('messages').innerHTML = '';
            await fetch('/clear', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ session_id: sessionId })
            });
        }
    </script>
</body>
</html>
"""


@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '')
    session_id = data.get('session_id', 'default')

    if not message:
        return jsonify({'error': 'No message provided'}), 400

    if session_id not in chatbots:
        chatbots[session_id] = FunctionCallingChatbot()

    chatbot = chatbots[session_id]

    try:
        result = chatbot.chat(message)
        return jsonify({
            'response': result['final_response'],
            'tool_calls': result['tool_calls']
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/clear', methods=['POST'])
def clear():
    data = request.json
    session_id = data.get('session_id', 'default')

    if session_id in chatbots:
        chatbots[session_id].clear_history()

    return jsonify({'status': 'cleared'})


@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
