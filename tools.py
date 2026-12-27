from pypdf import PdfReader
import subprocess
import webbrowser
import datetime
import json
import os

MEMORY_FILE = os.path.expanduser("~/jarvis/memory.json")


# =============================
# APP CONTROL
# =============================

APPS = {
    "safari": "Safari",
    "chrome": "Google Chrome",
    "calculator": "Calculator",
    "notes": "Notes",
    "finder": "Finder",
    "spotify": "Spotify",
    "terminal": "Terminal",
    "textedit": "TextEdit",
}


def open_app(app_name):
    app_name = app_name.lower().strip()

    if app_name not in APPS:
        return False, f"I don't have permission to open {app_name} yet."

    subprocess.run(["open", "-a", APPS[app_name]])

    return True, f"Opening {app_name}."


# =============================
# WEBSITE CONTROL
# =============================

WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "chatgpt": "https://chatgpt.com",
}


def open_website(site):
    site = site.lower().strip()

    if site not in WEBSITES:
        return False, f"I don't have that website configured yet."

    webbrowser.open(WEBSITES[site])

    return True, f"Opening {site}."


# =============================
# TIME
# =============================

def get_time():
    current_time = datetime.datetime.now().strftime("%I:%M %p")

    return f"The current time is {current_time}."


# =============================
# MEMORY
# =============================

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


def remember(text):

    memory = load_memory()

    if text not in memory:
        memory.append(text)
        save_memory(memory)

        return "Understood. I'll remember that."

    return "I already have that in my memory."


def recall():

    memory = load_memory()

    if not memory:
        return "My memory is currently empty."

    return "\n".join(
        f"{i}. {item}"
        for i, item in enumerate(memory, 1)
    )
# =============================
# FILE TOOLS
# =============================

HOME = os.path.expanduser("~")
DESKTOP = os.path.join(HOME, "Desktop")


def list_files(folder="Desktop"):

    folder_path = os.path.join(HOME, folder)

    if not os.path.isdir(folder_path):
        return f"I couldn't find the {folder} folder."

    files = os.listdir(folder_path)

    if not files:
        return f"The {folder} folder is empty."

    return "\n".join(files)


def find_files(filename, search_folder=""):

    if search_folder:
        folder_path = os.path.join(HOME, search_folder)
    else:
        folder_path = HOME

    if not os.path.isdir(folder_path):
        return "That folder doesn't exist."

    matches = []

    for root, directories, files in os.walk(folder_path):

        # Skip system and virtual-environment folders
        directories[:] = [
            d for d in directories
            if d not in [".venv", "__pycache__", ".git"]
        ]

        for file in files:

            if filename.lower() in file.lower():

                matches.append(
                    os.path.join(root, file)
                )

    if not matches:
        return f"I couldn't find {filename}."

    return "\n".join(matches[:50])

def create_folder(folder_name, location="Desktop"):

    location_path = os.path.join(HOME, location)

    if not os.path.isdir(location_path):
        return "That location doesn't exist."

    new_folder = os.path.join(
        location_path,
        folder_name
    )

    if os.path.exists(new_folder):
        return f"The folder {folder_name} already exists."

    os.makedirs(new_folder)

    return f"I created {folder_name} on your {location}."


def create_text_file(filename, content="", location="Desktop"):

    location_path = os.path.join(HOME, location)

    if not os.path.isdir(location_path):
        return "That location doesn't exist."

    file_path = os.path.join(
        location_path,
        filename
    )

    with open(file_path, "w") as file:
        file.write(content)

    return f"I created {filename} on your {location}."
# =============================
# FILE READING
# =============================

def read_file(filename):

    matches = []

    for root, directories, files in os.walk(HOME):

        directories[:] = [
            d for d in directories
            if d not in [".venv", "__pycache__", ".git"]
        ]

        for file in files:

            if file.lower() == filename.lower():

                matches.append(
                    os.path.join(root, file)
                )

    if not matches:
        return f"I couldn't find {filename}."

    file_path = matches[0]

    allowed_extensions = [
        ".txt",
        ".md",
        ".py",
        ".json",
        ".csv"
    ]

    extension = os.path.splitext(file_path)[1].lower()

    if extension not in allowed_extensions:
        return "I found the file, but I can't read this file type yet."

    try:

        with open(
            file_path,
            "r",
            encoding="utf-8",
            errors="ignore"
        ) as file:

            content = file.read()

        # Prevent sending enormous files to the AI
        if len(content) > 12000:
            content = content[:12000] + "\n\n[File truncated]"

        return f"FILE: {file_path}\n\n{content}"

    except Exception as error:

        return f"I couldn't read the file: {error}"
# =============================
# PDF READING
# =============================

def read_pdf(filename):

    matches = []

    for root, directories, files in os.walk(HOME):

        directories[:] = [
            d for d in directories
            if d not in [".venv", "__pycache__", ".git"]
        ]

        for file in files:

            if file.lower() == filename.lower():

                matches.append(
                    os.path.join(root, file)
                )

    if not matches:
        return f"I couldn't find {filename}."

    pdf_path = matches[0]

    try:

        reader = PdfReader(pdf_path)

        text = ""

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

            if len(text) >= 12000:
                break

        if not text.strip():
            return "I found the PDF, but I couldn't extract readable text from it."

        return f"FILE: {pdf_path}\n\n{text[:12000]}"

    except Exception as error:

        return f"I couldn't read the PDF: {error}"
# =============================
# YOUTUBE SEARCH
# =============================

def search_youtube(query):

    import subprocess
    import urllib.parse

    search_url = (
        "https://www.youtube.com/results?search_query="
        + urllib.parse.quote_plus(query)
    )

    subprocess.Popen([
        "open",
        search_url
    ])

    return f"Searching YouTube for {query}"
