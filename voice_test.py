import sounddevice as sd
import whisper
import numpy as np

SAMPLE_RATE = 16000
DURATION = 5
MICROPHONE = 2

print("Loading Whisper...")
model = whisper.load_model("base")

print("\nJARVIS is listening...")
print("Speak now!")

audio = sd.rec(
    int(DURATION * SAMPLE_RATE),
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="float32",
    device=MICROPHONE
)

sd.wait()

audio = audio.flatten()

print("Processing...")

result = model.transcribe(audio)

print("\nYou said:")
print(result["text"])