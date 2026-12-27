import json
import urllib.request

from tools import (
    open_app,
    open_website,
    get_time,
    remember,
    recall,
    list_files,
    find_files,
    create_folder,
    create_text_file,
    read_file,
    read_pdf
)
def ask_brain(user_text):

    prompt = f"""
You are JARVIS, Sudheer's personal AI assistant.

Understand what Sudheer wants and select the correct action.

Available actions:

1. OPEN_APP
2. OPEN_WEBSITE
3. GET_TIME
4. REMEMBER
5. RECALL
6. LIST_FILES
7. FIND_FILES
8. CREATE_FOLDER
9. CREATE_TEXT_FILE
Use when the user asks you to create a text file.

10. READ_FILE
Use when the user asks you to read the contents of a text/code/JSON file.

11. SUMMARIZE_FILE
Use when the user asks you to summarize, explain, or understand a text/code/JSON file.

12. READ_PDF
Use when the user asks you to read a PDF.

13. SUMMARIZE_PDF
Use when the user asks you to summarize or explain a PDF.

14. CHAT
Use for normal questions and conversation.
Format:
{{"action":"ACTION_NAME","value":"VALUE"}}

Examples:

User: Open Safari
{{"action":"OPEN_APP","value":"safari"}}

User: Open YouTube
{{"action":"OPEN_WEBSITE","value":"youtube"}}

User: What time is it?
{{"action":"GET_TIME","value":""}}

User: Read my assignment.pdf
{{"action":"READ_PDF","value":"assignment.pdf"}}

User: Summarize my assignment.pdf
{{"action":"SUMMARIZE_PDF","value":"assignment.pdf"}}

User: Explain this PDF
{{"action":"SUMMARIZE_PDF","value":"assignment.pdf"}}

User: Remember that I like gaming
{{"action":"REMEMBER","value":"I like gaming"}}

User: Summarize memory.json
{{"action":"SUMMARIZE_FILE","value":"memory.json"}}

User: Explain voice_jarvis.py
{{"action":"SUMMARIZE_FILE","value":"voice_jarvis.py"}}

User: Tell me what tools.py does
{{"action":"SUMMARIZE_FILE","value":"tools.py"}}
User: What do you remember?
{{"action":"RECALL","value":""}}

User: What files are on my Desktop?
{{"action":"LIST_FILES","value":"Desktop"}}

User: Find my Python files
{{"action":"FIND_FILES","value":".py"}}

User: Create a folder called College
{{"action":"CREATE_FOLDER","value":"College"}}

User: Create a text file called notes.txt
{{"action":"CREATE_TEXT_FILE","value":"notes.txt"}}

User: What is the capital of India?
{{"action":"CHAT","value":"What is the capital of India?"}}

User: Read memory.json
{{"action":"READ_FILE","value":"memory.json"}}

User: Read my voice_jarvis.py
{{"action":"READ_FILE","value":"voice_jarvis.py"}}

User: What's inside tools.py?
{{"action":"READ_FILE","value":"tools.py"}}
Do not show reasoning.
Do not use markdown.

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

        content = result["message"]["content"].strip()

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        start = content.find("{")
        end = content.find("}", start) + 1

        if start != -1 and end > start:
            return json.loads(content[start:end])

        raise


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
        return "Here is what I remember:\n" + recall()

    if action == "LIST_FILES":
        return list_files(value)

    if action == "FIND_FILES":
        return find_files(value)

    if action == "CREATE_FOLDER":
        return create_folder(value)

    if action == "CREATE_TEXT_FILE":
        return create_text_file(value)

    if action == "READ_FILE":
        return read_file(value)

    if action == "SUMMARIZE_FILE":
        content = read_file(value)

        return chat_with_qwen(
            f"""Read the following file and give Sudheer a short, useful summary.

File:
{content}

Do not show reasoning.
Keep the answer concise and natural."""
        )

    if action == "READ_PDF":
        return read_pdf(value)

    if action == "SUMMARIZE_PDF":
        content = read_pdf(value)

        return chat_with_qwen(
            f"""Read the following PDF content and give Sudheer a short, useful summary.

PDF:
{content}

Do not show reasoning.
Keep the answer concise and natural."""
        )

    if action == "CHAT":
        return chat_with_qwen(value)

    return "I'm not sure how to perform that action."


def run_agent(user_text):

    result = ask_brain(user_text)

    print("DEBUG:", result)

    return execute_action(result)
