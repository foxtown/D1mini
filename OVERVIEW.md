# Overview & Setup Notes

Deeper reference for the D1 mini board: pin mapping, gotchas, and how to set up
each toolchain from a clean machine. For everyday commands see the
[README](README.md).

---

## The board

The **WeMos / LOLIN D1 mini** is a compact ESP8266 dev board in a Wemos form
factor. It exposes 11 GPIO pins and a single analog input, all at **3.3 V logic**
(the pins are *not* 5 V tolerant — feed them 3.3 V only).

- **MCU:** Espressif ESP8266EX, single-core 32-bit Tensilica L106 @ 80 MHz
  (boostable to 160 MHz).
- **RAM:** ~50 KB usable heap (the ESP8266 is memory-constrained — watch
  allocations).
- **Flash:** 4 MB.
- **Wi-Fi:** 802.11 b/g/n, station + access-point modes.
- **USB–serial bridge:** CH340C on clones, CP2104 on genuine LOLIN boards. Make
  sure the matching USB driver is installed so the board enumerates as a COM port.

### Onboard LED gotcha

The blue onboard LED is wired to **GPIO2** and is **active-LOW**: driving the pin
`LOW`/`0` turns the LED **on**, `HIGH`/`1` turns it **off**. This trips up almost
everyone the first time. GPIO2 also doubles as a boot-strapping pin, so avoid
holding it low at reset.

## Pin map (D-labels → GPIO)

| Silk | GPIO | Notes |
|------|------|-------|
| D0 | 16 | No interrupt / PWM; used for deep-sleep wake |
| D1 | 5  | Default I²C SCL |
| D2 | 4  | Default I²C SDA |
| D3 | 0  | Pulled-up; **boot mode** pin (don't hold low at reset) |
| D4 | 2  | Pulled-up; **onboard LED** (active-LOW); boot pin |
| D5 | 14 | SPI SCK |
| D6 | 12 | SPI MISO |
| D7 | 13 | SPI MOSI |
| D8 | 15 | Pulled-down; **boot** pin (don't pull high at reset) |
| RX | 3  | UART RX |
| TX | 1  | UART TX |
| A0 | ADC | Analog in, 0–1.0 V at the chip (board divider ~0–3.2 V) |

In MicroPython you address pins by **GPIO number**, e.g. the onboard LED is
`machine.Pin(2)`, not `D4`.

---

## Setting up from scratch

### 1. Serial driver

Install the CH340 (clone) or CP210x (genuine) USB-serial driver, plug the board
in, and confirm it shows up as a COM port. On this machine it is **COM7**.

### 2. MicroPython toolchain (current)

```bash
pip install mpremote esptool pyserial

# Download firmware from https://micropython.org/download/ESP8266_GENERIC/
# then:
esptool --port COM7 erase-flash
esptool --port COM7 --baud 460800 write-flash \
        --flash-mode dio --flash-size 4MB 0x0 ESP8266_GENERIC-<version>.bin
```

Verify it's alive:

```bash
python -m mpremote connect COM7 exec "import sys, machine, gc; \
print(sys.version); print(machine.freq()//1_000_000,'MHz'); print(gc.mem_free(),'bytes free')"
```

### 3. Arduino toolchain (legacy / optional)

```bash
# Add the ESP8266 board package
arduino-cli config add board_manager.additional_urls \
  http://arduino.esp8266.com/stable/package_esp8266com_index.json
arduino-cli core update-index
arduino-cli core install esp8266:esp8266

# Build & flash
arduino-cli compile --fqbn esp8266:esp8266:d1_mini_clone D1mini
arduino-cli upload  -p COM7 --fqbn esp8266:esp8266:d1_mini_clone D1mini
```

---

## Serial notes & troubleshooting

- **Two baud rates.** The ESP8266 ROM bootloader prints boot diagnostics at
  **74880 baud** at power-on — this looks like garbage at other speeds and is
  normal. Your program's `print()` output uses whatever you set (here **115200**).
- **`could not enter raw repl` right after flashing.** The first connection often
  collides with the boot banner. Just retry the command once the board settles.
- **DTR/RTS auto-reset.** The USB-serial chip's DTR/RTS lines are wired to
  RESET/GPIO0 to enter the bootloader. When opening the port with plain pyserial,
  clear both (`setDTR(False); setRTS(False)`) so you don't accidentally hold the
  board in reset.
- **Windows console encoding.** Boot garbage bytes can crash `print()` under the
  default cp1252 console. Filter to printable ASCII before printing captured
  serial data.
- **Stop a runaway loop.** In `mpremote repl`, press **Ctrl-C** to break into the
  `>>>` prompt; `main.py` will otherwise loop forever on every boot.

## What the test does

Both [`main.py`](main.py) and [`D1mini/D1mini.ino`](D1mini/D1mini.ino):

1. Print a startup banner (the C++ version also dumps chip ID and free heap).
2. Toggle the onboard LED (GPIO2) on for 0.5 s, off for 0.5 s.
3. Print `Blink #N` each cycle so you can confirm liveness over serial even
   without watching the LED.
