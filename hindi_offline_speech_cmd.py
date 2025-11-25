#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import json
import subprocess
import datetime

import pyaudio
import vosk


MODEL_PATH_HI = "C:/Users/Asus/Downloads/vosk-model-small-hi-0.22/vosk-model-small-hi-0.22"
MODEL_PATH_EN = "C:/Users/Asus/OneDrive/Documents/OneDrive/Pictures/vosk-model-small-en-in-0.4"


def show_time() -> None:
    now = datetime.datetime.now()
    # Format time in 24-hour HH:MM:SS
    time_str = now.strftime("%H:%M:%S")
    print(f"वर्तमान समय है: {time_str}")


def open_notepad() -> None:
    try:
        subprocess.Popen(["notepad.exe"])  # Windows Notepad
        print("नोटपैड खोला जा रहा है...")
    except Exception as e:
        print(f"नोटपैड खोलने में त्रुटि: {e}")


def stop_system() -> None:
    print("सिस्टम बंद किया जा रहा है। अलविदा!")
    sys.exit(0)


def execute_command(text: str) -> None:
    if not text:
        return

    t = text.lower()

    # Time commands
    if ("समय" in t) or ("वक़्त" in t) or ("वक्त" in t) or ("time" in t) or ("clock" in t):
        show_time()
        return

    # Open commands -> open Notepad
    if ("खुलो" in t) or ("खोल" in t) or ("open" in t) or ("launch" in t):
        open_notepad()
        return

    # Stop commands
    if ("बंद" in t) or ("रुक जाओ" in t) or ("रोको" in t) or ("stop" in t):
        stop_system()
        return


def main() -> None:
    print("Vosk मॉडल लोड हो रहा है, कृपया प्रतीक्षा करें...")
    try:
        model_hi = vosk.Model(MODEL_PATH_HI)
        model_en = vosk.Model(MODEL_PATH_EN)
    except Exception as e:
        print(f"मॉडल लोड करने में त्रुटि: {e}\nकृपया सुनिश्चित करें कि पथ सही हैं:\nHI: {MODEL_PATH_HI}\nEN: {MODEL_PATH_EN}")
        sys.exit(1)

    sample_rate = 16000
    rec_hi = vosk.KaldiRecognizer(model_hi, sample_rate)
    rec_en = vosk.KaldiRecognizer(model_en, sample_rate)

    p = pyaudio.PyAudio()

    stream = p.open(format=pyaudio.paInt16,
                    channels=1,
                    rate=sample_rate,
                    input=True,
                    frames_per_buffer=4000)

    print("सिस्टम तैयार है। हिंदी/अंग्रेज़ी में कमांड बोलें: ('समय'/'time', 'खोल'/'open', 'रुक जाओ'/'stop')")
    print("Ctrl+C दबाकर बाहर निकलें।")

    try:
        stream.start_stream()
        while True:
            data = stream.read(4000, exception_on_overflow=False)
            if len(data) == 0:
                continue

            hi_ok = rec_hi.AcceptWaveform(data)
            en_ok = rec_en.AcceptWaveform(data)

            if hi_ok:
                try:
                    result_json = rec_hi.Result()
                    result = json.loads(result_json)
                    text = result.get("text", "").strip()
                    if text:
                        print(f"[Hindi] पहचाना गया: {text}")
                        execute_command(text)
                except Exception as e:
                    print(f"परिणाम संसाधित करने में त्रुटि: {e}")
            elif en_ok:
                try:
                    result_json = rec_en.Result()
                    result = json.loads(result_json)
                    text = result.get("text", "").strip()
                    if text:
                        print(f"[English] Recognized: {text}")
                        execute_command(text)
                except Exception as e:
                    print(f"Error processing result: {e}")
            else:
                # Optional: show partials
                partial_hi_json = rec_hi.PartialResult()
                partial_en_json = rec_en.PartialResult()
                try:
                    partial_hi = json.loads(partial_hi_json).get("partial", "").strip()
                except Exception:
                    partial_hi = ""
                try:
                    partial_en = json.loads(partial_en_json).get("partial", "").strip()
                except Exception:
                    partial_en = ""
                partial = partial_hi or partial_en
                if partial:
                    print(f"(आंशिक) {partial}", end="\r", flush=True)

    except KeyboardInterrupt:
        print("\nउपयोगकर्ता द्वारा रोक दिया गया।")
    finally:
        try:
            if stream.is_active():
                stream.stop_stream()
        except Exception:
            pass
        try:
            stream.close()
        except Exception:
            pass
        try:
            p.terminate()
        except Exception:
            pass
        print("ऑडियो स्ट्रीम बंद कर दी गई है।")


if __name__ == "__main__":
    main()
