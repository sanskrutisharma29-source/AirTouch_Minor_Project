# AI-Based Hand Gesture Mouse Control System

## Project overview
This is a Python minor project that uses a webcam and MediaPipe hand-landmark tracking
to control the computer mouse using hand gestures.

## Features
- AI-based hand landmark detection with MediaPipe
- Index finger movement controls the cursor
- Thumb-index pinch performs a left click
- Index + middle fingers enter scroll mode
- Pause/resume with P and quit with Q
- Cursor smoothing to reduce jitter

## Requirements
- Windows, macOS, or Linux computer
- Python 3.10 or 3.11 recommended
- Working webcam
- VS Code with the Python extension

## Setup in VS Code

1. Extract this ZIP file.
2. Open the `AI_Hand_Mouse_Control` folder in VS Code.
3. Open Terminal > New Terminal.
4. Create a virtual environment:

   Windows:
   ```powershell
   py -3.11 -m venv .venv
   .venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

5. Install the libraries:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

6. Run:

   ```bash
   python main.py
   ```

## Gesture guide
- Index finger up, middle finger down: move cursor.
- Touch thumb and index finger: left click.
- Index + middle fingers up, other fingers down: scroll.
- Press P in the camera window: pause/resume.
- Press Q in the camera window: quit.

## Troubleshooting
- If MediaPipe installation fails, use Python 3.10 or 3.11 in a fresh virtual environment.
- If the webcam does not open, close other camera apps and try changing `CAMERA_INDEX` in `main.py` from 0 to 1.
- On macOS, allow camera and accessibility permissions.
- On Linux, ensure the current user has permission to access the webcam and desktop input.
- If mouse movement is too fast or shaky, reduce `SMOOTHING` or increase it slightly for more responsive movement.

## Safety
Test with a clear desktop and keep the cursor away from important buttons.
PyAutoGUI's corner fail-safe is enabled. Move the cursor to a screen corner to stop
mouse actions if necessary.
