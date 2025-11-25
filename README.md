# Hindi & English Offline Speech Command System

## 1. Project Overview

This project is an **offline voice-controlled command system** that understands both **Hindi** and **English**. It listens through the microphone, recognizes what the user says (without using internet), and executes simple commands such as:

- **Show current time**
- **Open Notepad (Windows)**
- **Stop/exit the application**

There are two modes:

- **`hindi_offline_speech_cmd.py`** – Console-based, listens in both Hindi and English and executes commands.
- **`dual_speech_recog_cmd.py`** – GUI-based application with a window that shows recognized text and allows switching between Hindi and English.

This system is useful for **hands‑free control**, **demos**, and **basic Hindi/English voice command interfaces** on Windows.

---

## 2. Features

- **Offline speech recognition** using Vosk (no internet required after model download).
- **Supports two languages**:
  - Hindi (HI)
  - English (Indian accent, EN-IN)
- **Command execution**:
  - Show time
  - Open Notepad
  - Exit application safely
- **Real-time microphone input** using PyAudio.
- **GUI mode** (`dual_speech_recog_cmd.py`):
  - Simple window built with Tkinter
  - Scrollable text area to see recognized speech
  - Button to switch between Hindi and English listening modes

---

## 3. Technologies Used

- **Programming Language**: Python 3
- **Speech Recognition Engine**: [Vosk](https://alphacephei.com/vosk/)
- **Audio Input**: [PyAudio](https://people.csail.mit.edu/hubert/pyaudio/)
- **GUI Framework** (for dual mode): Tkinter (Python standard library)
- **OS Integration**: `subprocess` (for opening Notepad), `datetime`, `sys`, `json`

---

## 4. Project Structure

```text
speech recognization system/
├── dual_speech_recog_cmd.py        # GUI-based dual language speech command app
├── hindi_offline_speech_cmd.py     # Console-based Hindi/English speech command app
├── models/                         # Folder for Vosk models (Hindi + English)
│   ├── vosk-model-small-hi-0.22/
│   │   └── hi/                     # Hindi model folder used by the code
│   └── vosk-model-small-en-in-0.4/
│       └── en/                     # English (India) model folder used by the code
└── README.md                       # Project documentation (this file)
```

> Note: The exact contents of `models/` depend on how you extract the Vosk model archives.

---

## 5. Prerequisites for the Client

- **Operating System**: Windows (Notepad integration is Windows-specific).
- **Python**: Python 3.9+ recommended.
- **Microphone**: A working microphone connected to the system.
- **Internet (only once)**: Required only to download the Vosk models the first time.

---

## 6. Installation & Setup

### 6.1. Create and Activate Virtual Environment (Recommended)

From the project folder (`speech recognization system`):

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 6.2. Install Required Python Packages

Install the dependencies:

```bash
pip install vosk pyaudio
```

> If `pyaudio` installation fails on Windows, you may need to install it using a pre-built wheel from a trusted source and then run `pip install <wheel-file>.whl`.

### 6.3. Download Vosk Speech Models

Download the following models from the official Vosk website or GitHub:

- **Hindi model**: `vosk-model-small-hi-0.22`
- **English (Indian) model**: `vosk-model-small-en-in-0.4`

Place them inside the `models` directory with the following structure:

```text
models/
├── vosk-model-small-hi-0.22/
│   └── hi/           # contents of the Hindi model
└── vosk-model-small-en-in-0.4/
    └── en/           # contents of the English model
```

The code in `dual_speech_recog_cmd.py` expects these relative paths:

```python
MODEL_PATH_HI = "models/vosk-model-small-hi-0.22/hi"
MODEL_PATH_EN = "models/vosk-model-small-en-in-0.4/en"
```

If your folder names or paths are different, update these constants accordingly.

> `hindi_offline_speech_cmd.py` currently uses **absolute paths** on the developer machine. For client use, these should be updated to relative paths similar to `dual_speech_recog_cmd.py` or adjusted to the client’s environment.

---

## 7. How to Run the Applications

### 7.1. Run the Console Version (Hindi + English)

Script: `hindi_offline_speech_cmd.py`

```bash
python hindi_offline_speech_cmd.py
```

What it does:

- Loads both Hindi and English models.
- Continuously listens from the microphone.
- Prints recognized text in the console.
- Executes commands based on recognized phrases.

Supported example commands:

- **Time (Hindi/English)**:
  - "समय क्या है" / "वक्त बताओ" / "time" / "clock"
- **Open Notepad**:
  - "खोल" / "खुलो" / "open" / "launch"
- **Stop application**:
  - "बंद" / "रुक जाओ" / "रोको" / "stop"

Press **Ctrl + C** in the terminal to exit manually.

> Note: The model paths (`MODEL_PATH_HI`, `MODEL_PATH_EN`) in this file may need to be adjusted to match the client’s system.

### 7.2. Run the GUI Version (Dual Speech Command)

Script: `dual_speech_recog_cmd.py`

```bash
python dual_speech_recog_cmd.py
```

What the GUI provides:

- A window titled **"Dual Speech Command (HI/EN)"**.
- Status label showing the current listening language (Hindi or English).
- A **"Switch to English / Switch to Hindi"** button to change active language.
- A scrollable text area showing recognized speech with language tags, for example:
  - `[Hindi] समय क्या है`
  - `[English] open notepad`

Supported example commands in GUI mode:

- **When listening in Hindi (status: HINDI)**:
  - Time: "समय", "वक़्त", "वक्त"
  - Open Notepad: "खुलो", "खोल"
  - Stop app: "बंद", "रुक जाओ", "रोको"

- **When listening in English (status: ENGLISH)**:
  - Time: "time", "clock"
  - Open Notepad: "open", "launch"
  - Stop app: "stop"

To **switch language**, simply click the button in the GUI.

To close, either say the **stop command** in the active language or close the window.

---

## 8. Error Handling & Common Issues

- **Model loading error**:
  - Message like: *"Error loading models: ... Make sure paths are correct"* means the folder paths for Vosk models are incorrect.
  - Solution: Check `MODEL_PATH_HI` and `MODEL_PATH_EN` and confirm the models are downloaded and extracted correctly.

- **Audio stream error**:
  - If microphone is not found or is busy, you may see *"Error opening audio stream"*.
  - Solution: Ensure a working microphone is connected and not used by another application.

- **PyAudio installation issue (Windows)**:
  - If `pip install pyaudio` fails, install using a wheel file for your Python version.

---

## 9. How the System Works (High-Level)

1. **Microphone audio capture** using PyAudio.
2. Audio is passed to **Vosk recognizers** for the selected language.
3. Recognized text (JSON result from Vosk) is parsed to extract the `text` field.
4. The text is checked for specific keywords (Hindi/English) to decide which command to run.
5. Commands are executed using Python standard libraries (e.g., `subprocess` for Notepad, `datetime` for time, graceful exit routines).

---

## 10. Customization for the Client

- **Change or add commands**:
  - Extend the `execute_command` logic (in either script) to add more keywords and actions.
- **Change models or languages**:
  - Replace Vosk models in the `models/` folder and update `MODEL_PATH_HI` / `MODEL_PATH_EN`.
- **Change target application**:
  - Instead of Notepad, you can launch other programs by changing the arguments to `subprocess.Popen`.

If you need, we can further customize the commands and user interface to match specific client requirements.
#   S p e e c h - r e c o g n i z a t i o n - E N - H I -  
 