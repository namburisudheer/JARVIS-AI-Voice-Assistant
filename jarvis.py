import subprocess
import json
import os

MEMORY_FILE = "memory.json"

SYSTEM_PROMPT = """
You are JARVIS, Sudheer's personal AI assistant.

Your name is JARVIS. Never introduce yourself as Qwen.
Qwen is only the local AI model powering you.

You are intelligent, calm, helpful, concise and professional.

You have access to a local memory system.
Use the memories provided to personalize your responses.

Do not claim you performed an action unless you actually have the ability to perform it.
Always respond as JARVIS.
"""


# -----------------------------
# MEMORY FUNCTIONS
# -----------------------------

def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return []

    try:
        with open(MEMORY_FILE, "r") as file:
            return json.load(file)
    except:
        return []


def save_memory(memory):
    with open(MEMORY_FILE, "w") as file:
        json.dump(memory, file, indent=4)


def add_memory(memory, text):
    if text not in memory:
        memory.append(text)
        save_memory(memory)


# -----------------------------
# START JARVIS
# -----------------------------

memory = load_memory()

print("=================================")
print("          JARVIS ONLINE")
print("=================================")
print(f"Memory loaded: {len(memory)} memories")
print("Type 'exit' to shut down JARVIS.")
print("Type 'memory' to see stored memories.\n")


while True:

    user_input = input("Sudheer: ")

    # Exit
    if user_input.lower() in ["exit", "quit", "bye"]:
        print("\nJARVIS: Shutting down. Goodbye, Sudheer.")
        break

    # Show memory
    if user_input.lower() == "memory":
        if memory:
            print("\nJARVIS MEMORY:")
            for i, item in enumerate(memory, 1):
                print(f"{i}. {item}")
        else:
            print("\nJARVIS: My memory is currently empty.")
        continue

    # Save memory manually
    if user_input.lower().startswith("remember "):

        memory_text = user_input[9:].strip()

        add_memory(memory, memory_text)

        print("\nJARVIS: Understood, Sudheer. I'll remember that.")
        continue

    # Build memory context
    memory_context = ""

    if memory:
        memory_context = "\n\nIMPORTANT MEMORIES:\n"

        for item in memory:
            memory_context += "- " + item + "\n"

    prompt = (
        SYSTEM_PROMPT
        + memory_context
        + "\n\nSudheer says:\n"
        + user_input
    )

    # Ask local AI
    result = subprocess.run(
        ["ollama", "run", "qwen3:8b", prompt],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print("JARVIS: I encountered an error.")
        print(result.stderr)
    else:
        print("\nJARVIS:", result.stdout.strip())