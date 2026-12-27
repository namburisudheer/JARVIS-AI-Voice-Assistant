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


# =============================
# BRAIN / PLANNER
# =============================

def ask_brain(user_text):

    prompt = f"""
You are JARVIS, Sudheer's personal AI assistant.

Your job is to understand the user's goal and decide whether it needs
one action or multiple actions.

AVAILABLE ACTIONS:

OPEN_APP
OPEN_WEBSITE
GET_TIME
REMEMBER
RECALL
LIST_FILES
FIND_FILES
CREATE_FOLDER
CREATE_TEXT_FILE
READ_FILE
SUMMARIZE_FILE
READ_PDF
SUMMARIZE_PDF
CHAT

IMPORTANT:

If the user requests ONE operation, return:

{{"type":"action","action":"ACTION_NAME","value":"VALUE"}}

If the user requests MULTIPLE operations, return:

{{"type":"task","steps":[
    {{"action":"ACTION_NAME","value":"VALUE"}},
    {{"action":"ACTION_NAME","value":"VALUE"}}
]}}

For multiple operations:
- Put the steps in the correct order.
- Maximum 8 steps.
- Do not skip requested operations.
- Do not add unnecessary operations.

EXAMPLES:

User: Open Safari

{{"type":"action","action":"OPEN_APP","value":"safari"}}

User: What time is it?

{{"type":"action","action":"GET_TIME","value":""}}

User: Create a folder called College

{{"type":"action","action":"CREATE_FOLDER","value":"College"}}

User: Create a text file called notes.txt

{{"type":"action","action":"CREATE_TEXT_FILE","value":"notes.txt"}}

User: Create a folder called Python and create notes.txt inside it

{{"type":"task","steps":[
    {{"action":"CREATE_FOLDER","value":"Python"}},
    {{"action":"CREATE_TEXT_FILE","value":"Python/notes.txt"}}
]}}

User: Create a folder called JARVIS Level 3 Test and create a notes.txt file inside it

{{"type":"task","steps":[
    {{"action":"CREATE_FOLDER","value":"JARVIS Level 3 Test"}},
    {{"action":"CREATE_TEXT_FILE","value":"JARVIS Level 3 Test/notes.txt"}}
]}}

User: What files are on my Desktop?

{{"type":"action","action":"LIST_FILES","value":"Desktop"}}

User: Find my Python files

{{"type":"action","action":"FIND_FILES","value":".py"}}

User: Read my voice_jarvis.py

{{"type":"action","action":"READ_FILE","value":"voice_jarvis.py"}}

User: Summarize my assignment.pdf

{{"type":"action","action":"SUMMARIZE_PDF","value":"assignment.pdf"}}

User: Remember that I like gaming

{{"type":"action","action":"REMEMBER","value":"I like gaming"}}

User: What do you remember?

{{"type":"action","action":"RECALL","value":""}}

User: What is the capital of India?

{{"type":"action","action":"CHAT","value":"What is the capital of India?"}}

RULES:

Return ONLY valid JSON.
Do not return multiple JSON objects.
Do not use markdown.
Do not explain your decision.
Do not show reasoning.

USER REQUEST:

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

        # Try to find the first JSON object
        start = content.find("{")
        end = content.rfind("}")

        if start != -1 and end != -1:
            return json.loads(content[start:end + 1])

        raise


# =============================
# NORMAL CHAT
# =============================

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
Do not use markdown.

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


# =============================
# EXECUTE ONE ACTION
# =============================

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

        # Support files inside folders
        if "/" in value:
            folder, filename = value.rsplit("/", 1)

            return create_text_file(
                filename,
                "",
                "Desktop/" + folder
            )

        return create_text_file(value)

    if action == "READ_FILE":
        return read_file(value)

    if action == "SUMMARIZE_FILE":

        content = read_file(value)

        return chat_with_qwen(
            f"""
Read the following file and give Sudheer a short useful summary.

FILE:

{content}

Do not show reasoning.
Keep the answer concise and natural.
"""
        )

    if action == "READ_PDF":
        return read_pdf(value)

    if action == "SUMMARIZE_PDF":

        content = read_pdf(value)

        return chat_with_qwen(
            f"""
Read the following PDF content and give Sudheer a short useful summary.

PDF:

{content}

Do not show reasoning.
Keep the answer concise and natural.
"""
        )

    if action == "CHAT":
        return chat_with_qwen(value)

    return "I'm not sure how to perform that action."


# =============================
# VERIFY ACTION
# =============================

def verify_action(action, value):

    import os

    desktop = os.path.expanduser("~/Desktop")

    if action == "CREATE_FOLDER":

        path = os.path.join(desktop, value)

        return os.path.isdir(path)

    if action == "CREATE_TEXT_FILE":

        if "/" in value:

            folder, filename = value.rsplit("/", 1)

            path = os.path.join(
                desktop,
                folder,
                filename
            )

        else:

            path = os.path.join(
                desktop,
                value
            )

        return os.path.isfile(path)

    return True


# =============================
# EXECUTE MULTI-STEP TASK
# =============================

def execute_task(steps):

    if not steps:
        return "I couldn't create a task."

    if len(steps) > 8:
        return "The task contains too many steps."

    for index, step in enumerate(steps, start=1):

        action = step.get("action")
        value = step.get("value", "")

        print(f"Task step {index}: {action} -> {value}")

        result = execute_action({
            "action": action,
            "value": value
        })

        print(f"Result: {result}")

        if not verify_action(action, value):

            return (
                f"Task stopped at step {index}. "
                f"I could not verify that {value} was created."
            )

    return "Task completed successfully."


# =============================
# MAIN AGENT
# =============================

def run_agent(user_text):

    result = ask_brain(user_text)

    print("DEBUG:", result)

    result_type = result.get("type", "action")

    if result_type == "task":

        steps = result.get("steps", [])

        return execute_task(steps)

    return execute_action(result)
