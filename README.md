# Voice Servo

Say a command into your laptop's microphone and an Arduino turns a servo.

Speech recognition runs offline with [Vosk](https://alphacephei.com/vosk/). The laptop sends each recognized command to the Arduino over USB serial, and the Arduino moves the servo smoothly and replies `OK <angle>`.

## Commands

| Say            | Servo moves to        |
|----------------|-----------------------|
| `left`         | 160°                  |
| `right`        | 20°                   |
| `center`       | 90°                   |
| `little left`  | current angle + 15°   |
| `little right` | current angle − 15°   |

Over serial you can also send a number from 0 to 180 to go straight to that angle.

## Hardware

- Arduino Uno (or a compatible board, CH340 clones work too)
- Hobby servo such as the SG90
- Wiring: servo signal → pin 9, power → 5V, ground → GND

## Setup

1. Open `voice_servo/voice_servo.ino` in the Arduino IDE and upload it to the board.
2. Close the Arduino Serial Monitor, because only one program can use the port at a time.
3. Install the Python dependencies:

   ```
   pip install -r requirements.txt
   ```

## Usage

```
python voice_servo.py               # listen to the mic and move the servo
python voice_servo.py --test        # no mic: run through every command once to check the link
python voice_servo.py --port COM5   # use a specific port instead of auto-detecting
```

The first run downloads the small English Vosk model (about 40 MB). After that it works offline. Each move prints how long the Arduino took to reply, in milliseconds.

## Authors

- Sriram Kandalai
- Sriya Hota
