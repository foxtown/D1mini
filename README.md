# D1 mini (ESP8266)

Test programs and setup notes for the **WeMos / LOLIN D1 mini**, an ESP8266-based
development board. The board currently runs **MicroPython**; a legacy Arduino/C++
sketch is kept for reference.

Both test programs do the same thing: blink the onboard LED once per second and
print a running counter over the serial console — the classic "is it alive?" test.

---

## Hardware

| | |
|---|---|
| Board | WeMos / LOLIN D1 mini (and CH340-based clones) |
| MCU | Espressif ESP8266 (Tensilica L106, 80 MHz) |
| Flash | 4 MB |
| Onboard LED | GPIO2 — **active-LOW** (`0`/`LOW` = on, `1`/`HIGH` = off) |
| USB–serial | CH340 (clones) or CP2104 (genuine LOLIN) |
| Serial port | `COM7` on this machine — yours may differ |

## Current firmware: MicroPython

- **MicroPython v1.28.0** (`ESP8266_GENERIC`), flashed at `0x0`.
- [`main.py`](main.py) is stored on the board and **runs automatically on boot**.

### Quick start

```bash
# Interactive REPL (Ctrl-] to exit, Ctrl-C to stop a running loop)
python -m mpremote connect COM7 repl

# Run a script from your PC without saving it to the board
python -m mpremote connect COM7 run main.py

# Copy a file onto the board (so it persists / auto-runs)
python -m mpremote connect COM7 fs cp main.py :main.py

# List files on the board
python -m mpremote connect COM7 fs ls
```

### Re-flashing MicroPython from scratch

```bash
# 1. Erase the whole chip
esptool --port COM7 erase-flash

# 2. Write the firmware image (download from micropython.org/download/ESP8266_GENERIC)
esptool --port COM7 --baud 460800 write-flash \
        --flash-mode dio --flash-size 4MB \
        0x0 ESP8266_GENERIC-<version>.bin
```

## Web server (HTML / CSS / JavaScript)

[`webserver.py`](webserver.py) connects the board to Wi-Fi and serves a
self-contained control page — a status "bulb" plus **ON / OFF / TOGGLE** buttons
that drive the onboard LED. The page uses `fetch()` to call `/on`, `/off`,
`/toggle`, and `/status` endpoints and auto-refreshes once a second.

```bash
# 1. Edit webserver.py and set WIFI_SSID / WIFI_PASSWORD
# 2. Copy it to the board
python -m mpremote connect COM7 fs cp webserver.py :webserver.py
# 3. Run it (prints the board's IP address)
python -m mpremote connect COM7 run webserver.py
# 4. Open http://<that-ip>/ from any device on the same network
```

To make it start automatically on boot, copy it as `main.py` instead
(`fs cp webserver.py :main.py`).

> **Security:** never commit real Wi-Fi credentials. The file ships with a
> `CHANGE_ME` password placeholder — keep it that way in git and set the real
> value only on the board.

## Legacy firmware: Arduino / C++

The original C++ sketch lives in [`D1mini/D1mini.ino`](D1mini/D1mini.ino). It was
built and flashed with **arduino-cli** and the `esp8266:esp8266` core.

> **Note:** flashing MicroPython erased the Arduino firmware. To go back, just
> re-compile and upload the sketch — the source is unchanged.

```bash
# Compile
arduino-cli compile --fqbn esp8266:esp8266:d1_mini_clone D1mini

# Upload
arduino-cli upload -p COM7 --fqbn esp8266:esp8266:d1_mini_clone D1mini

# Serial monitor (115200 baud)
arduino-cli monitor -p COM7 --config baudrate=115200
```

*(Use `esp8266:esp8266:d1_mini` for a genuine LOLIN board instead of a clone.)*

---

## Repository layout

```
D1mini/
├── README.md          ← this file
├── OVERVIEW.md        ← deeper technical / setup notes
├── main.py            ← MicroPython blink test (auto-runs on boot)
├── webserver.py       ← MicroPython Wi-Fi web server + LED control page
└── D1mini/
    └── D1mini.ino     ← legacy Arduino/C++ test sketch
```

## Toolchain

| Tool | Purpose | Version used |
|------|---------|--------------|
| [MicroPython](https://micropython.org/) | On-device Python runtime | 1.28.0 |
| [`mpremote`](https://docs.micropython.org/en/latest/reference/mpremote.html) | Talk to the board / copy files | 1.28.0 |
| [`esptool`](https://github.com/espressif/esptool) | Flash firmware | 5.3.0 |
| [`arduino-cli`](https://arduino.github.io/arduino-cli/) | Build/flash the C++ sketch | 1.5.1 |

See [OVERVIEW.md](OVERVIEW.md) for full setup-from-scratch instructions and the
GPIO pin map.
