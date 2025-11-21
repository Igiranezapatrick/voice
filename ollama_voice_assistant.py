# Ollama Voice Assistant for Windows 10 + Python 3.14
# Uses sounddevice instead of PyAudio to record audio
# Uses Windows TTS to speak responses
# Connects to local Ollama server

import sounddevice as sd
import numpy as np
import speech_recognition as sr
from io import BytesIO
import soundfile as sf
import requests
import subprocess
import sys

# --- CONFIGURATION ---
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3"

# --- FUNCTIONS ---

def listen_to_microphone(duration=5, fs=44100):
    """Record audio using sounddevice and convert to text with Google SpeechRecognition"""
    print("Listening...")
    # Record audio
    recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
    sd.wait()
    # Save recording to in-memory WAV
    audio_bytes = BytesIO()
    sf.write(audio_bytes, recording, fs, format='WAV')
    audio_bytes.seek(0)
    # Use SpeechRecognition to process
    r = sr.Recognizer()
    with sr.AudioFile(audio_bytes) as source:
        audio_data = r.record(source)
    try:
        text = r.recognize_google(audio_data)
        print("You said:", text)
        return text
    except sr.UnknownValueError:
        print("Could not understand audio.")
        return None
    except sr.RequestError as e:
        print(f"Request error; {e}")
        return None

def ask_ollama(prompt):
    """Send text prompt to Ollama local server and get response"""
    payload = {"model": MODEL_NAME, "prompt": prompt}
    response = requests.post(OLLAMA_URL, json=payload, stream=True)
    full_response = ""
    for line in response.iter_lines():
        if line:
            try:
                data = line.decode("utf-8")
                full_response += data
            except:
                pass
    return full_response

def speak_text(text):
    """Use Windows TTS (PowerShell) to speak text"""
    if sys.platform == "win32":
        subprocess.call([
            "powershell",
            "-Command",
            f"Add-Type –AssemblyName System.speech; "
            f"(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{text}')"
        ])
    else:
        subprocess.call(["say", text])  # macOS

# --- MAIN LOOP ---
if __name__ == "__main__":
    while True:
        user_text = listen_to_microphone()
        if not user_text:
            continue

        if user_text.lower() in ["exit", "quit", "stop"]:
            print("Assistant shutting down.")
            break

        print("Sending to Ollama...")
        response = ask_ollama(user_text)
        print(f"Assistant: {response}")

        print("Speaking response...")
        speak_text(response)
