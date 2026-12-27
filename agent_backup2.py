import json
import urllib.request

from tools import (
    open_app,
    open_website,
    get_time,
    remember,
    recall
)


def ask_brain(user_text):

    prompt = f"""
You are JARVIS, a personal AI assistant.

Your job is to understand what the user wants and select an action.

Available actions:

1. OPEN_APP
Use for opening Mac applications.

2. OPEN_WEBSITE
Use for opening websites.

3. GET_TIME
Use when the user asks for the current time.

4. REMEMBER
Use when the user asks you to remember something.

5. RECALL
Use when the user asks what you remember.

6. CHAT
Use for normal questions and conversation.

IMPORTANT:
Return ONLY valid JSON.
Do NOT explain your reasoning.
Do NOT use markdown.
Do NOT use code blocks.

Format:

{{"action":"ACTION_NAME","value":"VALUE"}}

Examples:

User: Open Safari
{{"action":"OPEN_APP","value":"safari"}}

User: Open YouTube
{{"action":"OPEN_WEBSITE","value":"youtube"}}

User: What time is it?
{{"action":"GET_TIME","value":""}}

User: Remember that I like gaming
{{"action":"REMEMBER","value":"I like gaming"}}

User: What do you remember about me?
{{"action":"RECALL","value":""}}

User: What is the capital of India?
{{"action":"CHAT","value":"What is the capital of India?"}}

User request:
{user_text}
"""

    data = {
        "model": "qwen3:8b",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "think": False,
        "stream": False
    }

    request = urllib.request.Request(
        "http://localhost:11434/api/chat",
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(request) as response:
        result = json.loads(response.read().decode("utf-8"))

    answer = result["message"]["content"].strip()

    return json.loads(answer)


def execute_action(result):

    action = result.get("action")
    value = result.get("value", "")

    if action == "OPEN_APP":
        _, response = open_app(value)
        return response

    if action == "OPEN_WEBSITE":
        _, response = open_website(value)
        return response

    if action == "GET_TIME":
        return get_time()

    if action == "REMEMBER":
        return remember(value)

    if action == "RECALL":
        memories = recall()

        return "Here is what I remember:\n" + memories

    if action == "CHAT":
        return chat_with_qwen(value)

    return "I'm not sure how to perform that action."


def chat_with_qwen(text):

    data = {
        "model": "qwen3:8b",
        "messages": [
            {
                "role": "user",
                "content": f"""
You are JARVIS, Sudheer's personal AI assistant.

Answer briefly and naturally.

Do not show reasoning.
Do not mention Qwen.
Do not say Thinking.

User:
{text}
"""
            }
        ],
        "think": False,
        "stream": False
    }

    request = urllib.request.Request(
        "http://localhost:11434/api/chat",
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(request) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result["message"]["content"].strip()


def run_agent(user_text):

    result = ask_brain(user_text)

    print("DEBUG:", result)

    return execute_action(result)
