# Hand Gesture Mouse Control

Control your mouse cursor using hand gestures captured by your webcam. Built with Python, MediaPipe, and PyAutoGUI.

## Features
- **Move Cursor:** Point with your index finger.
- **Left Click:** Bend your index finger.
- **Right Click:** Bend your middle finger.
- **Scroll:** Open your hand (all fingers up) and move up/down.

## Installation

1.  Clone the repository.
2.  Create a virtual environment (recommended):
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
3.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

Run the script:
```bash
python hand_mouse.py
```

## Troubleshooting
- **Camera Permissions:** Ensure your terminal has camera access in System Settings.
- **Camera Index:** If the camera doesn't open, try changing the index in `hand_mouse.py` (line 20) from `0` to `1`.
