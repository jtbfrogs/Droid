import subprocess
import threading
import time
import sys
import os

# Use the current Python interpreter
PYTHON_EXEC = sys.executable

print("[✓] Using Python from:", sys.executable)

def run_chatbot():
    subprocess.run([PYTHON_EXEC, os.path.join("chatbot", "brain.py")])

def run_vision():
    subprocess.run([PYTHON_EXEC, os.path.join("vision", "vision.py")])

def main():
    print("[✓] Starting Droid Brain with:", PYTHON_EXEC)

    vision_thread = threading.Thread(target=run_vision)
    vision_thread.start()

    time.sleep(2)
    run_chatbot()

if __name__ == "__main__":
    main()
