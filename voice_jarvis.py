import whisper
import sounddevice as sd
import numpy as np
import subprocess
import tempfile
import os

from agent import run_agent


MODEL = "base"

print("Loading Whisper...")
whisper_model = whisper.load_model(MODEL)


def speak(text):

    if not text:
        return

    print("JARVIS:", text)

    subprocess.run(
        ["say", text],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )


def listen():

    print("\nListening...")

    duration = 5
    sample_rate = 16000

    recording = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    recording = recording.flatten()

    with tempfile.NamedTemporaryFile(
        suffix=".wav",
        delete=False
    ) as temp:

        temp_file = temp.name

    import scipy.io.wavfile as wav

    wav.write(
        temp_file,
        sample_rate,
        recording
    )

    print("Processing...")

    result = whisper_model.transcribe(
        temp_file,
        fp16=False
    )

    os.remove(temp_file)

    text = result["text"].strip()

    return text


print("""
=================================
          JARVIS ONLINE
=================================

Say something to JARVIS.

Say "shutdown JARVIS" to exit.
""")


while True:

    try:

        user_text = listen()

        if not user_text:
            continue

        print("You:", user_text)

        if "shutdown jarvis" in user_text.lower():
            speak("Shutting down. Goodbye, Sudheer.")
            break

        response = run_agent(user_text)

        speak(response)

    except KeyboardInterrupt:

        print("\nJARVIS stopped.")
        break

    except Exception as error:

        print("Error:", error)
        speak("I encountered an error.")
