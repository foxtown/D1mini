# MicroPython web server for the WeMos/LOLIN D1 mini (ESP8266)
#
# Connects to Wi-Fi and serves a single self-contained HTML/CSS/JavaScript
# page that lets you control the onboard LED from any browser on the network.
#
# Usage:
#   1. Set WIFI_SSID / WIFI_PASSWORD below.
#   2. Copy to the board:  mpremote connect COM7 fs cp webserver.py :webserver.py
#   3. Run it:             mpremote connect COM7 run webserver.py
#      (or rename to main.py on the board to auto-start on boot)
#   4. Open the printed IP address in a browser.

import network
import socket
import machine
import time
import gc

WIFI_SSID = "FoxHouse"
WIFI_PASSWORD = "CHANGE_ME"

# Onboard LED: GPIO2, active-LOW (0 = on, 1 = off)
led = machine.Pin(2, machine.Pin.OUT, value=1)


def led_is_on():
    return led.value() == 0


def connect_wifi(timeout=15):
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    if not sta.isconnected():
        print("Connecting to %s ..." % WIFI_SSID)
        sta.connect(WIFI_SSID, WIFI_PASSWORD)
        start = time.time()
        while not sta.isconnected():
            if time.time() - start > timeout:
                raise RuntimeError("Wi-Fi connect timed out")
            time.sleep(0.5)
    ip = sta.ifconfig()[0]
    print("Connected. IP:", ip)
    return ip


# ---------------------------------------------------------------------------
# The web page: HTML + CSS + JavaScript, all in one string.
# The JS talks back to the board with fetch() calls to /on, /off, /toggle, /status.
# ---------------------------------------------------------------------------
def page(ip):
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>D1 mini Control</title>
<style>
  :root { color-scheme: light dark; }
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh;
    display: flex; align-items: center; justify-content: center;
    font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
    background: #0f172a; color: #e2e8f0;
  }
  .card {
    background: #1e293b; padding: 2rem 2.25rem; border-radius: 16px;
    box-shadow: 0 10px 40px rgba(0,0,0,.4); width: min(92vw, 360px);
    text-align: center;
  }
  h1 { margin: 0 0 .25rem; font-size: 1.4rem; }
  .sub { margin: 0 0 1.5rem; color: #94a3b8; font-size: .85rem; }
  .bulb {
    width: 96px; height: 96px; border-radius: 50%; margin: 0 auto 1.5rem;
    background: #334155; transition: all .25s;
    display: flex; align-items: center; justify-content: center; font-size: 2.5rem;
  }
  .bulb.on {
    background: #fde047;
    box-shadow: 0 0 40px 10px rgba(253,224,71,.6);
  }
  .state { font-weight: 600; margin-bottom: 1.25rem; letter-spacing: .05em; }
  .btns { display: flex; gap: .6rem; }
  button {
    flex: 1; padding: .75rem 0; border: 0; border-radius: 10px;
    font-size: 1rem; font-weight: 600; cursor: pointer; color: #fff;
    transition: transform .05s, opacity .2s;
  }
  button:active { transform: scale(.96); }
  .on-btn { background: #16a34a; }
  .off-btn { background: #dc2626; }
  .toggle-btn { background: #2563eb; }
  .foot { margin-top: 1.5rem; font-size: .72rem; color: #64748b; }
</style>
</head>
<body>
  <div class="card">
    <h1>&#128268; D1 mini</h1>
    <p class="sub">ESP8266 &middot; __IP__</p>
    <div id="bulb" class="bulb">&#128161;</div>
    <div id="state" class="state">&hellip;</div>
    <div class="btns">
      <button class="on-btn"     onclick="send('/on')">ON</button>
      <button class="off-btn"    onclick="send('/off')">OFF</button>
      <button class="toggle-btn" onclick="send('/toggle')">TOGGLE</button>
    </div>
    <div class="foot">Onboard LED &middot; GPIO2</div>
  </div>
<script>
  const bulb  = document.getElementById('bulb');
  const state = document.getElementById('state');

  function render(on) {
    bulb.classList.toggle('on', on);
    state.textContent = on ? 'LED IS ON' : 'LED IS OFF';
  }
  async function send(path) {
    const r = await fetch(path);
    render((await r.text()).trim() === 'on');
  }
  // Poll status once a second so the UI stays in sync.
  async function refresh() {
    try { const r = await fetch('/status'); render((await r.text()).trim() === 'on'); }
    catch (e) {}
  }
  refresh();
  setInterval(refresh, 1000);
</script>
</body>
</html>""".replace("__IP__", ip)


def serve(ip):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", 80))
    s.listen(5)
    print("Web server ready:  http://%s/" % ip)

    while True:
        try:
            conn, addr = s.accept()
            req = conn.recv(512)
            # Parse the requested path from the first line: "GET /path HTTP/1.1"
            try:
                path = req.split()[1].decode()
            except (IndexError, ValueError):
                path = "/"

            if path == "/on":
                led.value(0)
                body, ctype = ("on" if led_is_on() else "off"), "text/plain"
            elif path == "/off":
                led.value(1)
                body, ctype = ("on" if led_is_on() else "off"), "text/plain"
            elif path == "/toggle":
                led.value(1 - led.value())
                body, ctype = ("on" if led_is_on() else "off"), "text/plain"
            elif path == "/status":
                body, ctype = ("on" if led_is_on() else "off"), "text/plain"
            else:
                body, ctype = page(ip), "text/html"

            conn.send("HTTP/1.1 200 OK\r\nContent-Type: %s\r\n"
                      "Connection: close\r\n\r\n" % ctype)
            conn.sendall(body)
            conn.close()
            gc.collect()
        except OSError:
            try:
                conn.close()
            except Exception:
                pass


def main():
    ip = connect_wifi()
    serve(ip)


if __name__ == "__main__":
    main()
