"""Voice-controlled servo: say a command, the Arduino turns the servo.

Usage:
  python voice_servo.py           listen to the mic and send commands
  python voice_servo.py --test    no mic: send each command once to check the Arduino link
  python voice_servo.py --port COM5   use a specific port instead of auto-detecting
"""
import argparse
import json
import queue
import sys
import time

import serial
from serial.tools import list_ports

COMMANDS = ["left", "right", "center", "little left", "little right"]
BAUD = 9600


def find_arduino_port():
    """Return the first port that looks like an Arduino (genuine or CH340 clone)."""
    for p in list_ports.comports():
        info = f"{p.description} {p.manufacturer or ''}".lower()
        if any(key in info for key in ("arduino", "ch340", "usb serial", "usb-serial")):
            return p.device
    return None


def connect(port):
    arduino = serial.Serial(port, BAUD, timeout=3)
    time.sleep(2)  # the Arduino restarts when the port opens
    print(f"Connected on {port}. Arduino says:",
          arduino.readline().decode(errors="ignore").strip())
    return arduino


def send(arduino, command):
    """Send one command, wait for 'OK <angle>', return (reply, milliseconds)."""
    start = time.time()
    arduino.write((command + "\n").encode())
    reply = arduino.readline().decode(errors="ignore").strip()
    return reply, (time.time() - start) * 1000


def test_mode(arduino):
    for command in ["center", "left", "right", "little left", "little right", "center"]:
        reply, ms = send(arduino, command)
        print(f"Sent: {command:<13} -> Arduino: {reply:<8} ({ms:.0f} ms)")


def voice_mode(arduino):
    import sounddevice as sd
    from vosk import KaldiRecognizer, Model

    model = Model(lang="en-us")  # downloads ~40 MB the first time, then offline
    mic_rate = int(sd.query_devices(kind="input")["default_samplerate"])
    # Only listen for our command words -> much more accurate
    recognizer = KaldiRecognizer(model, mic_rate, json.dumps(COMMANDS + ["[unk]"]))

    audio = queue.Queue()

    def on_audio(indata, frames, time_info, status):
        audio.put(bytes(indata))

    with sd.RawInputStream(samplerate=mic_rate, blocksize=8000, dtype="int16",
                           channels=1, callback=on_audio):
        print("Listening... say: " + ", ".join(COMMANDS) + "  (Ctrl+C to stop)")
        while True:
            if recognizer.AcceptWaveform(audio.get()):
                text = json.loads(recognizer.Result()).get("text", "")
                if text in COMMANDS:
                    reply, ms = send(arduino, text)
                    print(f"Heard: {text:<13} -> Arduino: {reply:<8} ({ms:.0f} ms)")
                elif text:
                    print(f"Heard: {text}  (ignored)")


def main():
    parser = argparse.ArgumentParser(description="Voice-controlled servo")
    parser.add_argument("--port", help="serial port, e.g. COM5 (default: auto-detect)")
    parser.add_argument("--test", action="store_true", help="test the Arduino link without the mic")
    args = parser.parse_args()

    port = args.port or find_arduino_port()
    if not port:
        print("No Arduino found. Ports seen:", [p.device for p in list_ports.comports()])
        print("Plug it in, or run with --port COMx")
        sys.exit(1)

    try:
        arduino = connect(port)
    except serial.SerialException as e:
        print(f"Could not open {port}: {e}")
        print("If it says 'Access is denied', close the Arduino Serial Monitor and try again.")
        sys.exit(1)

    try:
        if args.test:
            test_mode(arduino)
        else:
            voice_mode(arduino)
    except KeyboardInterrupt:
        print("Stopped")
    finally:
        arduino.close()


if __name__ == "__main__":
    main()
