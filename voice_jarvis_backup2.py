import sounddevice as sd
import whisper

from agent import run_agent


SAMPLE_RATE = 16000
DURATION = 5
MICROPHONE = 2


print("Loading Whisper...")

whisper_model = whisper.load_model("base")


print("""
=================================
          JARVIS ONLINE
=================================

Say "shutdown JARVIS" to exit.
""")


def speak(text):

    import subprocess

    subprocess.run([
        "say",
        text
    ])


while True:

    print("\n🎙️ Listening...")

    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        device=MICROPHONE
    )

    sd.wait()

    print("🧠 Processing...")

    audio = audio.flatten()

    result = whisper_model.transcribe(
        audio,
        fp16=False
    )

    text = result["text"].strip()

    if not text:
        print("JARVIS: I didn't hear anything.")
        continue

    print(f"\nYou: {text}")


    # Shutdown
    if "shutdown jarvis" in text.lower():

        speak("Shutting down, Sudheer. Goodbye.")

        break


    try:

        response = run_agent(text)

        print(f"JARVIS: {response}")

        if response:
            speak(response)

    except Exception as error:

        print("JARVIS ERROR:", error)

        speak("I encountered an error while processing that request.")
