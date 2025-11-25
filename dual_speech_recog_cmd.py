#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import json
import subprocess
import datetime
import threading
import queue
import tkinter as tk
import tkinter.scrolledtext as scrolledtext

import pyaudio
import vosk

# Constants: Relative model paths and audio params
MODEL_PATH_HI = "models/vosk-model-small-hi-0.22/hi"
MODEL_PATH_EN = "models/vosk-model-small-en-in-0.4/en"
CHUNK_SIZE = 4096
SAMPLE_RATE = 16000

# Global state
# Note: GUI runs on main thread. Audio runs in a daemon thread.


def _format_time() -> str:
    now = datetime.datetime.now()
    return now.strftime("%H:%M:%S")


def show_time() -> None:
    print(f"Time: {_format_time()}")


def open_notepad() -> None:
    try:
        subprocess.Popen(["notepad.exe"])  # Windows Notepad
        print("Opening Notepad...")
    except Exception as e:
        print(f"Error opening Notepad: {e}")


def stop_system() -> None:
    print("Stopping system. Goodbye!")
    # Use after to let GUI close gracefully
    if _app_instance is not None:
        _app_instance.root.after(50, _app_instance.root.quit)
    else:
        sys.exit(0)


def update_gui(text: str, lang_tag: str = "") -> None:
    """Deprecated direct GUI update helper. Kept for compatibility, uses root.after."""
    if _app_instance is None:
        return
    display_text = text if not lang_tag else f"[{lang_tag}] {text}"
    def _do():
        _app_instance.text_area.configure(state='normal')
        _app_instance.text_area.insert(tk.END, display_text + "\n")
        _app_instance.text_area.see(tk.END)
        _app_instance.text_area.configure(state='disabled')
    _app_instance.root.after(0, _do)


def _update_status_label() -> None:
    # Kept for backward compat; not used in final class-based flow
    pass


def _switch_language(to_lang: str | None = None) -> None:
    # Kept for backward compat; not used in final class-based flow
    pass


def execute_command(text: str) -> None:
    # Kept for backward compat; not used in final class-based flow
    pass


def listen_and_process() -> None:
    # Kept for backward compat; not used in final class-based flow
    pass


class SpeechApp:
    def __init__(self) -> None:
        self.master = tk.Tk()
        self.master.title("Dual Speech Command (HI/EN)")
        self.master.geometry("720x400")

        # State
        self.current_language_model: str = 'HI'
        self.audio_queue: "queue.Queue[dict]" = queue.Queue()
        self._audio_thread: threading.Thread | None = None
        self._should_run = True
        self._p: pyaudio.PyAudio | None = None
        self._stream: pyaudio.Stream | None = None
        self._rec_hi = None
        self._rec_en = None

        # Widgets
        self.status_var = tk.StringVar(value="Listening: HINDI")
        self.status_label = tk.Label(self.master, textvariable=self.status_var, font=("Segoe UI", 12, "bold"))
        self.status_label.pack(pady=(10, 5))

        # Language switch button
        self.switch_button = tk.Button(
            self.master,
            text="Switch to English",  # default since starting in HI
            command=self.toggle_language,
            font=("Segoe UI", 11)
        )
        self.switch_button.pack(pady=(0, 6))

        self.recognized_text = scrolledtext.ScrolledText(self.master, wrap=tk.WORD, height=14, font=("Segoe UI", 12))
        self.recognized_text.configure(state='disabled')
        self.recognized_text.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)

        # Start listening thread after UI is ready
        self._audio_thread = threading.Thread(target=self.listen_and_process, daemon=True)
        self._audio_thread.start()

        # Start periodic queue processing on the main thread
        self.master.after(200, self.process_queue)

        # Graceful close
        self.master.protocol("WM_DELETE_WINDOW", self.stop)

    def process_queue(self) -> None:
        """Poll the audio_queue and update GUI safely from the main thread."""
        try:
            while True:
                item = self.audio_queue.get_nowait()
                # Support both dict payload and raw string for robustness
                if isinstance(item, dict):
                    display_line = item.get("display", "")
                    clean_text = item.get("text", "")
                else:
                    display_line = str(item)
                    # Attempt to strip language tag if present like "[Hindi] text"
                    clean_text = display_line
                    if "] " in clean_text:
                        clean_text = clean_text.split("] ", 1)[1]

                # Ensure single-line append with trailing newline
                if not display_line.endswith("\n"):
                    display_line += "\n"

                self.recognized_text.configure(state='normal')
                self.recognized_text.insert(tk.END, display_line)
                self.recognized_text.see(tk.END)
                self.recognized_text.configure(state='disabled')

                # Execute commands for final results only (queue contains finals only now)
                if clean_text:
                    self.execute_command(clean_text)
        except queue.Empty:
            pass

        # Schedule next poll
        self.master.after(200, self.process_queue)

    def execute_command(self, text: str) -> None:
        if not text:
            return
        t = text.lower()

        # System commands based on active language
        if self.current_language_model == 'HI':
            if ("समय" in t) or ("वक़्त" in t) or ("वक्त" in t):
                self._show_time()
                return
            if ("खुलो" in t) or ("खोल" in t):
                self._open_notepad()
                return
            if ("बंद" in t) or ("रुक जाओ" in t) or ("रोको" in t):
                self.stop()
                return
        else:  # EN
            if ("time" in t) or ("clock" in t):
                self._show_time()
                return
            if ("open" in t) or ("launch" in t):
                self._open_notepad()
                return
            if ("stop" in t):
                self.stop()
                return

    def _set_language(self, lang: str) -> None:
        self.current_language_model = 'HI' if lang.upper() == 'HI' else 'EN'
        self.status_var.set(f"Listening: {'HINDI' if self.current_language_model == 'HI' else 'ENGLISH'}")
        # Update button label to indicate the target language after click
        self.switch_button.config(text=("Switch to English" if self.current_language_model == 'HI' else "Switch to Hindi"))

    def _toggle_language(self) -> None:
        self._set_language('EN' if self.current_language_model == 'HI' else 'HI')

    def toggle_language(self) -> None:
        """Bound to the GUI button: toggles language and updates UI labels."""
        self._toggle_language()

    def _show_time(self) -> None:
        print(f"Time: {datetime.datetime.now().strftime('%H:%M:%S')}")

    def _open_notepad(self) -> None:
        try:
            subprocess.Popen(["notepad.exe"])  # Windows Notepad
            print("Opening Notepad...")
        except Exception as e:
            print(f"Error opening Notepad: {e}")

    def listen_and_process(self) -> None:
        print("Loading Vosk models, please wait...")
        try:
            model_hi = vosk.Model(MODEL_PATH_HI)
            model_en = vosk.Model(MODEL_PATH_EN)
        except Exception as e:
            print(
                f"Error loading models: {e}\nMake sure paths are correct:\nHI: {MODEL_PATH_HI}\nEN: {MODEL_PATH_EN}"
            )
            return

        self._rec_hi = vosk.KaldiRecognizer(model_hi, SAMPLE_RATE)
        self._rec_en = vosk.KaldiRecognizer(model_en, SAMPLE_RATE)

        self._p = pyaudio.PyAudio()
        try:
            self._stream = self._p.open(format=pyaudio.paInt16,
                                        channels=1,
                                        rate=SAMPLE_RATE,
                                        input=True,
                                        frames_per_buffer=CHUNK_SIZE)
        except Exception as e:
            print(f"Error opening audio stream: {e}")
            try:
                self._p.terminate()
            except Exception:
                pass
            self._p = None
            return

        print("Ready. Speak commands in Hindi or English. Use 'change language' or 'switch to english/hindi'.")

        try:
            self._stream.start_stream()
            while self._should_run:
                data = self._stream.read(CHUNK_SIZE, exception_on_overflow=False)
                if not data:
                    continue

                rec = self._rec_hi if self.current_language_model == 'HI' else self._rec_en
                lang_tag = 'Hindi' if self.current_language_model == 'HI' else 'English'

                if rec.AcceptWaveform(data):
                    try:
                        result_json = rec.Result()
                        result = json.loads(result_json)
                        text = result.get("text", "").strip()
                        if text:
                            # Queue only finalized single-line string with language tag
                            display_line = f"[{lang_tag}] {text}\n"
                            self.audio_queue.put({"display": display_line, "text": text})
                    except Exception as e:
                        print(f"Error processing result: {e}")
        except Exception as e:
            print(f"Audio loop error: {e}")
        finally:
            self._close_audio()
            print("Audio stream closed.")

    def _close_audio(self) -> None:
        try:
            if self._stream is not None and self._stream.is_active():
                self._stream.stop_stream()
        except Exception:
            pass
        try:
            if self._stream is not None:
                self._stream.close()
        except Exception:
            pass
        try:
            if self._p is not None:
                self._p.terminate()
        except Exception:
            pass
        self._stream = None
        self._p = None

    def stop(self) -> None:
        # Called from UI close or 'stop' voice command
        self._should_run = False
        self.master.after(50, self.master.quit)

    def run(self) -> None:
        self.master.mainloop()


if __name__ == "__main__":
    app = SpeechApp()
    app.run()
