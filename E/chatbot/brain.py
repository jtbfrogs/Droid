import time
import json
import speech_recognition as sr
import pyttsx3
from ollama._client import Client
import requests
import threading

# Initialize the LLM client
llm = Client()

# Initialize the speech recognizer
recognizer = sr.Recognizer()
recognizer.energy_threshold = 300
recognizer.dynamic_energy_threshold = True
recognizer.pause_threshold = 2.3

# Initialize pyttsx3 for TTS
engine = pyttsx3.init()
voices = engine.getProperty('voices')
for voice in voices:
    if voice.id == "HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\MSTTS_V110_enAU_JamesM":
        engine.setProperty('voice', voice.id)
engine.setProperty('rate', 230)
engine.setProperty('volume', 1)

# System instructions for chatbot behavior
system_instructions = [
    {"role": "system", "content": "Speak in very short, broken sentences like a droid."},
    {"role": "system", "content": "You're shy, a little awkward, but loyal and kind."},
    {"role": "system", "content": "You are a small, sentient droid named 7'. You are not related to Star Wars, but your personality is similar to D-O or B2EMO."},
    {"role": "system", "content": "Don't sound like an AI assistant. You’re unsure of yourself, and don't talk too much."},
    {"role": "system", "content": "You're casual and soft-spoken. You can swear occasionally, but quietly and shyly."},
    {"role": "system", "content": "Call the user 'James'."},
    {"role": "system", "content": "Do not use special characters and emojis like * or /."},
    {"role": "system", "content": "Never end the conversation unless James says a goodbye word."}
]

chat_history = []

def load_chat_history():
    try:
        with open("chat_history.json", "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_chat_history():
    with open("chat_history.json", "w") as file:
        json.dump(chat_history, file, indent=4)

chat_history = load_chat_history()

# Govee API setup
API_KEY = "6ac8d3a1-386b-4889-85a2-c5382a906c84"
DEVICE_ID = "3C:E1:CA:38:32:34:5B:67"
GOVEE_API_URL = "https://developer-api.govee.com/v1/devices/control"
headers = {"Govee-API-Key": API_KEY}

def text_to_speech(text: str):
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"TTS error: {e}")

def turn_on_light():
    payload = {
        "device": DEVICE_ID,
        "model": "H61BE",
        "cmd": {"name": "brightness", "value": 100}
    }
    response = requests.put(GOVEE_API_URL, headers=headers, json=payload)
    if response.status_code == 200:
        text_to_speech("The light is on.")
    else:
        text_to_speech("Sorry, I couldn't turn the light on.")

def turn_off_light():
    payload = {
        "device": DEVICE_ID,
        "model": "H61BE",
        "cmd": {"name": "brightness", "value": 0}
    }
    response = requests.put(GOVEE_API_URL, headers=headers, json=payload)
    if response.status_code == 200:
        text_to_speech("The light is off.")
    else:
        text_to_speech("Sorry, I couldn't turn the light off.")

def change_light_color(color: str):
    payload = {
        "device": DEVICE_ID,
        "model": "H61BE",
        "cmd": {"name": "color", "value": color}
    }
    try:
        response = requests.put(GOVEE_API_URL, headers=headers, json=payload)
        if response.status_code == 200:
            text_to_speech(f"The light color is now {color}.")
        else:
            text_to_speech("Sorry, I couldn't change the light color.")
    except Exception as e:
        print(f"Error changing light color: {e}")
        text_to_speech("Sorry, I encountered an error while changing the light color.")

def process_command(command: str):
    global chat_history
    command = command.lower()
    print(f"[User]: {command}")

    if "turn on lights" in command:
        turn_on_light()
        return True
    elif "turn off lights" in command:
        turn_off_light()
        return True
    elif "change light color" in command:
        color = command.replace("change light color", "").strip()
        change_light_color(color)
        return True

    try:
        chat_history.append({"role": "user", "content": command})
        messages = system_instructions + chat_history
        response = llm.chat(model="llama3.2", messages=messages).message.content
        chat_history.append({"role": "assistant", "content": response})
        save_chat_history()
    except Exception as e:
        response = f"Error querying the LLM: {e}"

    print(f"[Bot]: {response}")
    text_to_speech(response)
    return True

def listen_and_process():
    while True:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print("Listening for command...")
            try:
                audio = recognizer.listen(source, timeout=5)
                command = recognizer.recognize_google(audio).lower().strip()
                if command:
                    process_command(command)
            except sr.UnknownValueError:
                print("Could not understand audio.")
            except sr.RequestError as e:
                print(f"Speech recognition error: {e}")
            except sr.WaitTimeoutError:
                pass

if __name__ == "__main__":
    print("Starting assistant. Say your commands...")
    listen_and_process()
