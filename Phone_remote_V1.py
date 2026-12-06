import os
import shutil
import socket
import subprocess
import time
from flask import Flask, jsonify, request

app = Flask(__name__)

MOD_SHIFT = 42
MOD_ALTGR = 100
MOD_CTRL_L = 29
MOD_ALT_L = 56
MOD_SHIFT_L = 42

# Format : caractere_azerty -> (keycode_evdev, [modificateurs])
AZERTY_KEYMAP = {
    " ": (57, []),
    # Minuscules AZERTY
    "a": (16, []),
    "z": (17, []),
    "e": (18, []),
    "r": (19, []),
    "t": (20, []),
    "y": (21, []),
    "u": (22, []),
    "i": (23, []),
    "o": (24, []),
    "p": (25, []),
    "q": (30, []),
    "s": (31, []),
    "d": (32, []),
    "f": (33, []),
    "g": (34, []),
    "h": (35, []),
    "j": (36, []),
    "k": (37, []),
    "l": (38, []),
    "m": (39, []),
    "w": (44, []),
    "x": (45, []),
    "c": (46, []),
    "v": (47, []),
    "b": (48, []),
    "n": (49, []),
    # Majuscules AZERTY
    "A": (16, [MOD_SHIFT]),
    "Z": (17, [MOD_SHIFT]),
    "E": (18, [MOD_SHIFT]),
    "R": (19, [MOD_SHIFT]),
    "T": (20, [MOD_SHIFT]),
    "Y": (21, [MOD_SHIFT]),
    "U": (22, [MOD_SHIFT]),
    "I": (23, [MOD_SHIFT]),
    "O": (24, [MOD_SHIFT]),
    "P": (25, [MOD_SHIFT]),
    "Q": (30, [MOD_SHIFT]),
    "S": (31, [MOD_SHIFT]),
    "D": (32, [MOD_SHIFT]),
    "F": (33, [MOD_SHIFT]),
    "G": (34, [MOD_SHIFT]),
    "H": (35, [MOD_SHIFT]),
    "J": (36, [MOD_SHIFT]),
    "K": (37, [MOD_SHIFT]),
    "L": (38, [MOD_SHIFT]),
    "M": (39, [MOD_SHIFT]),
    "W": (44, [MOD_SHIFT]),
    "X": (45, [MOD_SHIFT]),
    "C": (46, [MOD_SHIFT]),
    "V": (47, [MOD_SHIFT]),
    "B": (48, [MOD_SHIFT]),
    "N": (49, [MOD_SHIFT]),
    # Chiffres directs (Shift + rangee du haut)
    "1": (2, [MOD_SHIFT]),
    "2": (3, [MOD_SHIFT]),
    "3": (4, [MOD_SHIFT]),
    "4": (5, [MOD_SHIFT]),
    "5": (6, [MOD_SHIFT]),
    "6": (7, [MOD_SHIFT]),
    "7": (8, [MOD_SHIFT]),
    "8": (9, [MOD_SHIFT]),
    "9": (10, [MOD_SHIFT]),
    "0": (11, [MOD_SHIFT]),
    # Symboles de la rangee du haut
    "&": (2, []),
    "é": (3, []),
    '"': (4, []),
    "'": (5, []),
    "(": (6, []),
    "-": (7, []),
    "è": (8, []),
    "_": (9, []),
    "ç": (10, []),
    "à": (11, []),
    ")": (12, []),
    "=": (13, []),
    "+": (13, [MOD_SHIFT]),
    "°": (12, [MOD_SHIFT]),
    # Combinaisons AltGr courantes sur AZERTY
    "~": (3, [MOD_ALTGR]),
    "#": (4, [MOD_ALTGR]),
    "{": (5, [MOD_ALTGR]),
    "[": (6, [MOD_ALTGR]),
    "|": (7, [MOD_ALTGR]),
    "`": (8, [MOD_ALTGR]),
    "\\": (9, [MOD_ALTGR]),
    "^": (10, [MOD_ALTGR]),
    "@": (11, [MOD_ALTGR]),
    "]": (12, [MOD_ALTGR]),
    "}": (13, [MOD_ALTGR]),
    "€": (18, [MOD_ALTGR]),
    "¤": (27, [MOD_ALTGR]),
    # Ponctuation et autres symboles
    ",": (50, []),
    "?": (50, [MOD_SHIFT]),
    ";": (51, []),
    ".": (51, [MOD_SHIFT]),
    ":": (52, []),
    "/": (52, [MOD_SHIFT]),
    "!": (53, []),
    "§": (53, [MOD_SHIFT]),
    "<": (86, []),
    ">": (86, [MOD_SHIFT]),
    "$": (27, []),
    "£": (27, [MOD_SHIFT]),
    "*": (43, []),
    "µ": (43, [MOD_SHIFT]),
    "ù": (40, []),
    "%": (40, [MOD_SHIFT]),
}

DEAD_CIRCUMFLEX_MODS = []
DEAD_CIRCUMFLEX_KC = 26
DEAD_DIAERESIS_MODS = [MOD_SHIFT]
DEAD_DIAERESIS_KC = 26

# Format : caractere_accentue -> ((mods_morte, kc_morte), (mods_lettre, kc_lettre))
DEAD_ACCENT_MAP = {
    "â": ((DEAD_CIRCUMFLEX_MODS, DEAD_CIRCUMFLEX_KC), ([], 16)),
    "ê": ((DEAD_CIRCUMFLEX_MODS, DEAD_CIRCUMFLEX_KC), ([], 18)),
    "î": ((DEAD_CIRCUMFLEX_MODS, DEAD_CIRCUMFLEX_KC), ([], 23)),
    "ô": ((DEAD_CIRCUMFLEX_MODS, DEAD_CIRCUMFLEX_KC), ([], 24)),
    "û": ((DEAD_CIRCUMFLEX_MODS, DEAD_CIRCUMFLEX_KC), ([], 22)),
    "Â": ((DEAD_CIRCUMFLEX_MODS, DEAD_CIRCUMFLEX_KC), ([MOD_SHIFT], 16)),
    "Ê": ((DEAD_CIRCUMFLEX_MODS, DEAD_CIRCUMFLEX_KC), ([MOD_SHIFT], 18)),
    "Î": ((DEAD_CIRCUMFLEX_MODS, DEAD_CIRCUMFLEX_KC), ([MOD_SHIFT], 23)),
    "Ô": ((DEAD_CIRCUMFLEX_MODS, DEAD_CIRCUMFLEX_KC), ([MOD_SHIFT], 24)),
    "Û": ((DEAD_CIRCUMFLEX_MODS, DEAD_CIRCUMFLEX_KC), ([MOD_SHIFT], 22)),
    "ä": ((DEAD_DIAERESIS_MODS, DEAD_DIAERESIS_KC), ([], 16)),
    "ë": ((DEAD_DIAERESIS_MODS, DEAD_DIAERESIS_KC), ([], 18)),
    "ï": ((DEAD_DIAERESIS_MODS, DEAD_DIAERESIS_KC), ([], 23)),
    "ö": ((DEAD_DIAERESIS_MODS, DEAD_DIAERESIS_KC), ([], 24)),
    "ü": ((DEAD_DIAERESIS_MODS, DEAD_DIAERESIS_KC), ([], 22)),
    "ÿ": ((DEAD_DIAERESIS_MODS, DEAD_DIAERESIS_KC), ([], 21)),
}


def _emit_key_tap(tokens, kc, mods):
    for m in mods:
        tokens.append(f"{m}:1")
    tokens.append(f"{kc}:1")
    tokens.append(f"{kc}:0")
    for m in reversed(mods):
        tokens.append(f"{m}:0")


def build_ydotool_key_args(text):
    tokens = []
    for ch in text:
        if ch in DEAD_ACCENT_MAP:
            dead_pair, letter_pair = DEAD_ACCENT_MAP[ch]
            _emit_key_tap(tokens, dead_pair[1], dead_pair[0])
            _emit_key_tap(tokens, letter_pair[1], letter_pair[0])
        elif ch in AZERTY_KEYMAP:
            kc, mods = AZERTY_KEYMAP[ch]
            _emit_key_tap(tokens, kc, mods)
    return tokens


MOD_CTRL_L = 29
MOD_ALT_L = 56
MOD_SHIFT_L = 42

EXTENDED_KEY_CODES = {
    # Navigation & edition
    "enter": 28,
    "backspace": 14,
    "space": 57,
    "esc": 1,
    "tab": 15,
    "delete": 111,
    "home": 102,
    "end": 107,
    "page_up": 104,
    "page_down": 109,
    # Fleches directionnelles
    "up": 103,
    "down": 108,
    "left": 105,
    "right": 106,
    # Touches de fonction F1 - F12
    "f1": 59,
    "f2": 60,
    "f3": 61,
    "f4": 62,
    "f5": 63,
    "f6": 64,
    "f7": 65,
    "f8": 66,
    "f9": 67,
    "f10": 68,
    "f11": 87,
    "f12": 88,
}

COMBO_PRESETS = {
    "ctrl_c": ([MOD_CTRL_L], 46),       # Ctrl + C
    "ctrl_v": ([MOD_CTRL_L], 47),       # Ctrl + V
    "ctrl_x": ([MOD_CTRL_L], 45),       # Ctrl + X
    "ctrl_z": ([MOD_CTRL_L], 44),       # Ctrl + Z
    "ctrl_a": ([MOD_CTRL_L], 16),       # Ctrl + A (keycode 16 = 'a' en AZERTY)
    "ctrl_t": ([MOD_CTRL_L], 20),       # Ctrl + T
    "ctrl_w": ([MOD_CTRL_L], 17),       # Ctrl + W
    "ctrl_back": ([MOD_CTRL_L], 14),    # Ctrl + Backspace (effacer mot)
    "alt_tab": ([MOD_ALT_L], 15),       # Alt + Tab
    "alt_f4": ([MOD_ALT_L], 62),        # Alt + F4
}


def send_single_key_code(code):
    return run_tool(["ydotool", "key", f"{code}:1", f"{code}:0"])


def send_combo_keys(mods, code):
    tokens = [f"{m}:1" for m in mods]
    tokens.extend([f"{code}:1", f"{code}:0"])
    tokens.extend([f"{m}:0" for m in reversed(mods)])
    return run_tool(["ydotool", "key"] + tokens)


def send_azerty_text(text):
    if not text:
        return jsonify({"ok": True})
    tokens = build_ydotool_key_args(text)
    if not tokens:
        return jsonify({"ok": False, "error": "unsupported_characters"}), 400
    batch_size = 60
    for i in range(0, len(tokens), batch_size):
        chunk = tokens[i : i + batch_size]
        res = run_tool(["ydotool", "key"] + chunk)
        if isinstance(res, tuple) and res[1] != 200:
            return res
    return jsonify({"ok": True})


# --- Monitoring systeme ---

_prev_cpu_totals = None
_prev_cpu_idles = None


def read_cpu_usage():
    global _prev_cpu_totals, _prev_cpu_idles
    try:
        with open("/proc/stat", "r", encoding="utf-8") as f:
            line = f.readline()
        parts = line.split()
        if len(parts) < 5 or parts[0] != "cpu":
            return None
        vals = [int(x) for x in parts[1:]]
        idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
        total = sum(vals)
        if _prev_cpu_totals is None or _prev_cpu_idles is None:
            _prev_cpu_totals = total
            _prev_cpu_idles = idle
            time.sleep(0.08)
            with open("/proc/stat", "r", encoding="utf-8") as f:
                line2 = f.readline()
            vals2 = [int(x) for x in line2.split()[1:]]
            idle = vals2[3] + (vals2[4] if len(vals2) > 4 else 0)
            total = sum(vals2)
        diff_total = total - _prev_cpu_totals
        diff_idle = idle - _prev_cpu_idles
        _prev_cpu_totals = total
        _prev_cpu_idles = idle
        if diff_total <= 0:
            return 0.0
        usage = (1.0 - (diff_idle / diff_total)) * 100.0
        return round(max(0.0, min(100.0, usage)), 1)
    except Exception:
        return None


def read_ram_info():
    try:
        mem = {}
        with open("/proc/meminfo", "r", encoding="utf-8") as f:
            for line in f:
                if ":" in line:
                    k, v = line.split(":", 1)
                    num = "".join(ch for ch in v if ch.isdigit())
                    if num:
                        mem[k.strip()] = int(num)
        total_kb = mem.get("MemTotal", 0)
        avail_kb = mem.get("MemAvailable", mem.get("MemFree", 0))
        if total_kb <= 0:
            return None
        used_kb = max(0, total_kb - avail_kb)
        pct = round((used_kb / total_kb) * 100.0, 1)
        used_gb = round(used_kb / (1024 * 1024), 1)
        total_gb = round(total_kb / (1024 * 1024), 1)
        return {"percent": pct, "used_gb": used_gb, "total_gb": total_gb}
    except Exception:
        return None


def read_disk_info():
    try:
        st = os.statvfs("/")
        total = st.f_blocks * st.f_frsize
        free = st.f_bavail * st.f_frsize
        used = max(0, total - free)
        pct = round((used / total) * 100.0, 1) if total > 0 else 0.0
        return {
            "percent": pct,
            "used_gb": round(used / (1024 ** 3), 1),
            "total_gb": round(total / (1024 ** 3), 1),
        }
    except Exception:
        return None


def read_temperatures():
    temps = []
    base = "/sys/class/thermal"
    try:
        if os.path.isdir(base):
            for entry in sorted(os.listdir(base)):
                if not entry.startswith("thermal_zone"):
                    continue
                zdir = os.path.join(base, entry)
                tpath = os.path.join(zdir, "temp")
                type_path = os.path.join(zdir, "type")
                if not os.path.isfile(tpath):
                    continue
                with open(tpath, "r", encoding="utf-8") as tf:
                    raw = tf.read().strip()
                if not raw:
                    continue
                val = int(raw)
                deg = round(val / 1000.0, 1) if abs(val) > 200 else round(float(val), 1)
                label = entry
                if os.path.isfile(type_path):
                    with open(type_path, "r", encoding="utf-8") as lp:
                        lbl = lp.read().strip()
                        if lbl:
                            label = lbl
                temps.append({"label": label, "temp_c": deg})
    except Exception:
        pass
    return temps


def read_load_and_uptime():
    load_str = None
    uptime_str = None
    try:
        l1, l5, l15 = os.getloadavg()
        load_str = f"{l1:.2f} / {l5:.2f} / {l15:.2f}"
    except Exception:
        pass
    try:
        with open("/proc/uptime", "r", encoding="utf-8") as f:
            secs = float(f.read().split()[0])
        days = int(secs // 86400)
        hours = int((secs % 86400) // 3600)
        mins = int((secs % 3600) // 60)
        if days > 0:
            uptime_str = f"{days}j {hours}h {mins}m"
        else:
            uptime_str = f"{hours}h {mins}m"
    except Exception:
        pass
    return load_str, uptime_str


def read_battery_info():
    base = "/sys/class/power_supply"
    try:
        if not os.path.isdir(base):
            return None
        for entry in sorted(os.listdir(base)):
            pdir = os.path.join(base, entry)
            tpath = os.path.join(pdir, "type")
            if os.path.isfile(tpath):
                with open(tpath, "r", encoding="utf-8") as tf:
                    ptype = tf.read().strip()
            else:
                ptype = ""
            if ptype == "Battery" or entry.upper().startswith("BAT"):
                cap = None
                status = None
                cpath = os.path.join(pdir, "capacity")
                spath = os.path.join(pdir, "status")
                if os.path.isfile(cpath):
                    with open(cpath, "r", encoding="utf-8") as cf:
                        cap = cf.read().strip()
                if os.path.isfile(spath):
                    with open(spath, "r", encoding="utf-8") as sf:
                        status = sf.read().strip()
                if cap is not None:
                    return {"percent": f"{cap}%", "status": status or ""}
    except Exception:
        pass
    return None


def collect_system_metrics():
    load_str, uptime_str = read_load_and_uptime()
    return {
        "hostname": socket.gethostname(),
        "cpu_percent": read_cpu_usage(),
        "ram": read_ram_info(),
        "disk": read_disk_info(),
        "temperatures": read_temperatures(),
        "load": load_str,
        "uptime": uptime_str,
        "battery": read_battery_info(),
    }


HTML_PAGE = """<!DOCTYPE html>
<html>
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <title>ThinkPad Remote</title>
  <style>
    html, body {
      background: #111;
      color: #fff;
      font-family: Helvetica, Arial, sans-serif;
      margin: 0;
      padding: 8px;
      text-align: center;
      overflow: hidden;
      overscroll-behavior: none;
      touch-action: none;
      height: 100%;
    }
    h2 {
      font-size: 15px;
      margin: 2px 0 8px;
      color: #aaa;
    }
    .view {
      display: none;
    }
    .view.active {
      display: block;
    }
    .grid {
      width: 100%;
      border-collapse: separate;
      border-spacing: 6px;
    }
    button {
      width: 100%;
      height: 54px;
      font-size: 14px;
      font-weight: bold;
      color: #fff;
      background: #2b2b2b;
      border: 1px solid #444;
      border-radius: 8px;
      -webkit-appearance: none;
    }
    button:active {
      background: #0a84ff;
    }
    .danger {
      background: #5a1d1d;
      border-color: #833;
    }
    .nav-btn {
      background: #1f2d3d;
      border-color: #355273;
    }
    .icon {
      font-size: 17px;
      margin-right: 4px;
    }
    #status {
      margin: 6px 0 6px;
      font-size: 12px;
      color: #4cd964;
      min-height: 16px;
    }
    input[type="text"] {
      touch-action: manipulation;
    }
    #view-kbd {
      touch-action: pan-y;
      overflow-y: auto;
      max-height: 86vh;
    }
    .acc-wrap {
      margin: 6px 0 6px;
      text-align: left;
    }
    .acc-toggle {
      height: 40px;
      font-size: 13px;
      background: #23272e;
      border-color: #3d4452;
      text-align: left;
      padding: 0 10px;
    }
    .acc-panel {
      display: none;
      margin-top: 4px;
      padding: 4px;
      background: #17171a;
      border: 1px solid #2e2e36;
      border-radius: 8px;
    }
    .acc-panel.open {
      display: block;
    }
    .acc-panel button {
      height: 38px;
      font-size: 13px;
    }
    .mon-box {
      touch-action: pan-y;
      overflow-y: auto;
      max-height: 220px;
    }
    .pad {
      background: #1a1a1d;
      border: 1px solid #3c3c44;
      border-radius: 10px;
      height: 250px;
      line-height: 250px;
      color: #888;
      font-size: 14px;
      margin-bottom: 6px;
    }
    @media (orientation: landscape) {
      h2 {
        font-size: 13px;
        margin: 0 0 4px;
      }
      button {
        height: 40px;
        font-size: 13px;
      }
      .mouse-actions button,
      .footer-bar button {
        height: 36px;
        font-size: 13px;
      }
      .pad {
        height: 110px;
        line-height: 110px;
        margin-bottom: 4px;
      }
      .grid {
        border-spacing: 4px;
      }
      #status {
        margin: 2px 0 0;
        font-size: 11px;
      }
      .mon-box {
        max-height: 145px;
        padding: 5px 8px;
        font-size: 12px;
        margin-bottom: 4px;
      }
    }
    .kbd-box {
      margin: 8px 0 10px;
    }
    input[type="text"] {
      width: 68%;
      height: 42px;
      font-size: 15px;
      padding: 0 8px;
      border-radius: 8px;
      border: 1px solid #444;
      background: #1c1c1e;
      color: #fff;
    }
    .btn-send {
      width: 27%;
      height: 44px;
      font-size: 14px;
      vertical-align: middle;
    }
    .footer-bar {
      margin-top: 4px;
    }
    .footer-bar table {
      width: 100%;
      border-collapse: separate;
      border-spacing: 6px;
    }
    .footer-bar button {
      height: 44px;
      font-size: 14px;
    }
    .mouse-actions button {
      height: 44px;
      font-size: 14px;
    }
    .mon-box {
      background: #18181b;
      border: 1px solid #333;
      border-radius: 10px;
      padding: 8px 10px;
      text-align: left;
      font-size: 13px;
      margin-bottom: 8px;
    }
    .mon-row {
      padding: 5px 0;
      border-bottom: 1px solid #26262a;
    }
    .mon-row:last-child {
      border-bottom: none;
    }
    .mon-label {
      color: #9aa0a6;
      display: inline-block;
      min-width: 105px;
    }
    .mon-val {
      color: #fff;
      font-weight: bold;
    }
  </style>
</head>
<body>
  <div id="view-main" class="view active">
    <h2>ThinkPad Ubuntu</h2>
    <table class="grid">
      <tr>
        <td><button onclick="sendCmd('vol_down')">Vol -</button></td>
        <td><button onclick="sendCmd('mute')">Muet</button></td>
        <td><button onclick="sendCmd('vol_up')">Vol +</button></td>
      </tr>
      <tr>
        <td><button onclick="sendCmd('prev')">Precedent</button></td>
        <td><button onclick="sendCmd('play_pause')">Play / Pause</button></td>
        <td><button onclick="sendCmd('next')">Suivant</button></td>
      </tr>
      <tr>
        <td><button class="nav-btn" onclick="showView('mouse')"><span class="icon">&#128433;</span>Souris</button></td>
        <td><button class="nav-btn" onclick="showView('kbd')"><span class="icon">&#9000;</span>Clavier</button></td>
        <td><button class="nav-btn" onclick="showView('monitoring')">Monitoring</button></td>
      </tr>
      <tr>
        <td colspan="3"><button class="danger" onclick="sendCmd('lock')">Lock</button></td>
      </tr>
    </table>
  </div>

  <div id="view-mouse" class="view">
    <h2>Souris</h2>
    <div id="pad" class="pad">Glisser = bouger | Tap = clic gauche</div>
    <table class="grid mouse-actions">
      <tr>
        <td><button onclick="sendCmd('mouse_left')">Clic Gauche</button></td>
        <td><button onclick="sendCmd('mouse_right')">Clic Droit</button></td>
      </tr>
      <tr>
        <td><button class="nav-btn" onclick="sendWheel(3)">Monter</button></td>
        <td><button class="nav-btn" onclick="sendWheel(-3)">Descendre</button></td>
      </tr>
    </table>
    <div class="footer-bar">
      <table>
        <tr>
          <td><button class="nav-btn" onclick="showView('kbd')"><span class="icon">&#9000;</span>Clavier</button></td>
          <td><button onclick="showView('main')">Accueil</button></td>
        </tr>
      </table>
    </div>
  </div>

  <div id="view-kbd" class="view">
    <h2>Clavier (AZERTY)</h2>
    <div class="kbd-box">
      <input type="text" id="kbd-input" placeholder="Texte a envoyer...">
      <button class="btn-send" onclick="sendText()">Envoyer</button>
    </div>
    <table class="grid">
      <tr>
        <td><button onclick="sendKey('space')">Espace</button></td>
        <td><button onclick="sendKey('backspace')">Retour</button></td>
        <td><button onclick="sendKey('enter')">Entree</button></td>
      </tr>
      <tr>
        <td><button class="danger" onclick="sendKey('delete')">Suppr</button></td>
        <td colspan="2"><button class="danger" onclick="sendKey('ctrl_back')">Eff. Mot</button></td>
      </tr>
    </table>
    <div class="acc-wrap">
      <button type="button" id="acc-shortcuts-btn" class="acc-toggle" onclick="toggleAccordion('acc-shortcuts-panel', 'acc-shortcuts-btn')">&#9654; Raccourcis et combinaisons</button>
      <div id="acc-shortcuts-panel" class="acc-panel">
        <table class="grid">
          <tr>
            <td><button onclick="sendKey('esc')">Esc</button></td>
            <td><button onclick="sendKey('tab')">Tab</button></td>
            <td><button onclick="sendKey('delete')">Suppr</button></td>
          </tr>
          <tr>
            <td><button onclick="sendKey('left')">&#8592;</button></td>
            <td><button onclick="sendKey('up')">&#8593;</button></td>
            <td><button onclick="sendKey('down')">&#8595;</button></td>
          </tr>
          <tr>
            <td><button onclick="sendKey('right')">&#8594;</button></td>
            <td><button onclick="sendKey('home')">Debut</button></td>
            <td><button onclick="sendKey('end')">Fin</button></td>
          </tr>
          <tr>
            <td><button onclick="sendKey('page_up')">PgUp</button></td>
            <td><button onclick="sendKey('page_down')">PgDn</button></td>
            <td><button class="nav-btn" onclick="sendKey('alt_tab')">Alt+Tab</button></td>
          </tr>
          <tr>
            <td><button class="nav-btn" onclick="sendKey('ctrl_a')">Ctrl+A</button></td>
            <td><button class="nav-btn" onclick="sendKey('ctrl_c')">Ctrl+C</button></td>
            <td><button class="nav-btn" onclick="sendKey('ctrl_v')">Ctrl+V</button></td>
          </tr>
          <tr>
            <td><button class="nav-btn" onclick="sendKey('ctrl_x')">Ctrl+X</button></td>
            <td><button class="nav-btn" onclick="sendKey('ctrl_z')">Ctrl+Z</button></td>
            <td><button class="nav-btn" onclick="sendKey('ctrl_t')">Ctrl+T</button></td>
          </tr>
          <tr>
            <td><button class="nav-btn" onclick="sendKey('ctrl_w')">Ctrl+W</button></td>
            <td><button class="nav-btn" onclick="sendKey('alt_f4')">Alt+F4</button></td>
            <td><button onclick="sendKey('f1')">F1</button></td>
          </tr>
          <tr>
            <td><button onclick="sendKey('f2')">F2</button></td>
            <td><button onclick="sendKey('f3')">F3</button></td>
            <td><button onclick="sendKey('f4')">F4</button></td>
          </tr>
          <tr>
            <td><button onclick="sendKey('f5')">F5</button></td>
            <td><button onclick="sendKey('f6')">F6</button></td>
            <td><button onclick="sendKey('f7')">F7</button></td>
          </tr>
          <tr>
            <td><button onclick="sendKey('f8')">F8</button></td>
            <td><button onclick="sendKey('f9')">F9</button></td>
            <td><button onclick="sendKey('f10')">F10</button></td>
          </tr>
          <tr>
            <td><button onclick="sendKey('f11')">F11</button></td>
            <td><button onclick="sendKey('f12')">F12</button></td>
            <td></td>
          </tr>
        </table>
      </div>
    </div>
    <div class="footer-bar">
      <table>
        <tr>
          <td><button class="nav-btn" onclick="showView('mouse')"><span class="icon">&#128433;</span>Souris</button></td>
          <td><button onclick="showView('main')">Accueil</button></td>
        </tr>
      </table>
    </div>
  </div>

  <div id="view-monitoring" class="view">
    <h2>Monitoring</h2>
    <div id="mon-content" class="mon-box">
      <div class="mon-row"><span class="mon-label">Chargement...</span></div>
    </div>
    <div class="footer-bar">
      <table>
        <tr>
          <td><button class="nav-btn" onclick="refreshMonitoring()">Rafraichir</button></td>
          <td><button onclick="showView('main')">Accueil</button></td>
        </tr>
      </table>
    </div>
  </div>

  <div id="status">Pret</div>

  <script type="text/javascript">
    var monTimer = null;

    function toggleAccordion(panelId, btnId) {
      var panel = document.getElementById(panelId);
      var btn = document.getElementById(btnId);
      if (!panel) { return; }
      var isOpen = panel.className.indexOf('open') !== -1;
      if (isOpen) {
        panel.className = 'acc-panel';
        if (btn) { btn.innerHTML = '&#9654; Raccourcis et combinaisons'; }
      } else {
        panel.className = 'acc-panel open';
        if (btn) { btn.innerHTML = '&#9660; Raccourcis et combinaisons'; }
      }
    }

    function stopMonTimer() {
      if (monTimer !== null) {
        clearInterval(monTimer);
        monTimer = null;
      }
    }

    function showView(name) {
      var views = ['main', 'mouse', 'kbd', 'monitoring'];
      for (var i = 0; i < views.length; i++) {
        var el = document.getElementById('view-' + views[i]);
        if (views[i] === name) {
          el.className = 'view active';
        } else {
          el.className = 'view';
        }
      }
      stopMonTimer();
      if (name === 'monitoring') {
        refreshMonitoring();
        monTimer = setInterval(refreshMonitoring, 3000);
      }
      document.getElementById('status').innerHTML = 'Vue : ' + name;
    }

    function sendCmd(action) {
      var statusEl = document.getElementById('status');
      statusEl.innerHTML = 'Envoi : ' + action + '...';
      var xhr = new XMLHttpRequest();
      var url = '/cmd?action=' + encodeURIComponent(action) + '&t=' + new Date().getTime();
      xhr.open('GET', url, true);
      xhr.onreadystatechange = function () {
        if (xhr.readyState === 4) {
          if (xhr.status === 200) {
            statusEl.innerHTML = 'OK : ' + action;
          } else {
            statusEl.innerHTML = 'Erreur HTTP ' + xhr.status;
          }
        }
      };
      xhr.send(null);
    }

    function sendMove(dx, dy) {
      if (dx === 0 && dy === 0) { return; }
      var xhr = new XMLHttpRequest();
      var url = '/mouse?dx=' + dx + '&dy=' + dy + '&t=' + new Date().getTime();
      xhr.open('GET', url, true);
      xhr.send(null);
    }

    function sendWheel(delta) {
      if (!delta) { return; }
      var xhr = new XMLHttpRequest();
      var url = '/wheel?delta=' + delta + '&t=' + new Date().getTime();
      xhr.open('GET', url, true);
      xhr.send(null);
    }

    function sendText() {
      var inp = document.getElementById('kbd-input');
      var txt = inp.value;
      if (!txt) { return; }
      var xhr = new XMLHttpRequest();
      var url = '/type?text=' + encodeURIComponent(txt) + '&t=' + new Date().getTime();
      xhr.open('GET', url, true);
      xhr.onreadystatechange = function () {
        if (xhr.readyState === 4) {
          if (xhr.status === 200) {
            inp.value = '';
            document.getElementById('status').innerHTML = 'Texte envoye';
          } else {
            document.getElementById('status').innerHTML = 'Erreur HTTP ' + xhr.status;
          }
        }
      };
      xhr.send(null);
    }

    function sendKey(keyName) {
      var xhr = new XMLHttpRequest();
      var url = '/key?k=' + encodeURIComponent(keyName) + '&t=' + new Date().getTime();
      xhr.open('GET', url, true);
      xhr.onreadystatechange = function () {
        if (xhr.readyState === 4) {
          if (xhr.status === 200) {
            document.getElementById('status').innerHTML = 'Touche : ' + keyName;
          } else {
            document.getElementById('status').innerHTML = 'Erreur HTTP ' + xhr.status;
          }
        }
      };
      xhr.send(null);
    }

    function refreshMonitoring() {
      var box = document.getElementById('mon-content');
      if (!box) { return; }
      var xhr = new XMLHttpRequest();
      var url = '/stats?t=' + new Date().getTime();
      xhr.open('GET', url, true);
      xhr.onreadystatechange = function () {
        if (xhr.readyState === 4 && xhr.status === 200) {
          try {
            var data = JSON.parse(xhr.responseText);
            var html = '';
            html += '<div class="mon-row"><span class="mon-label">Hote</span><span class="mon-val">' + (data.hostname || '-') + '</span></div>';
            html += '<div class="mon-row"><span class="mon-label">CPU</span><span class="mon-val">' + (data.cpu_percent !== null && data.cpu_percent !== undefined ? data.cpu_percent + ' %' : 'N/A') + '</span></div>';
            if (data.ram) {
              html += '<div class="mon-row"><span class="mon-label">RAM</span><span class="mon-val">' + data.ram.percent + '% (' + data.ram.used_gb + ' / ' + data.ram.total_gb + ' Go)</span></div>';
            }
            if (data.disk) {
              html += '<div class="mon-row"><span class="mon-label">Disque (/)</span><span class="mon-val">' + data.disk.percent + '% (' + data.disk.used_gb + ' / ' + data.disk.total_gb + ' Go)</span></div>';
            }
            if (data.load) {
              html += '<div class="mon-row"><span class="mon-label">Charge</span><span class="mon-val">' + data.load + '</span></div>';
            }
            if (data.uptime) {
              html += '<div class="mon-row"><span class="mon-label">Uptime</span><span class="mon-val">' + data.uptime + '</span></div>';
            }
            if (data.battery) {
              html += '<div class="mon-row"><span class="mon-label">Batterie</span><span class="mon-val">' + data.battery.percent + (data.battery.status ? ' (' + data.battery.status + ')' : '') + '</span></div>';
            }
            if (data.temperatures && data.temperatures.length > 0) {
              var tParts = [];
              for (var i = 0; i < data.temperatures.length && i < 4; i++) {
                var item = data.temperatures[i];
                tParts.push(item.label + ': ' + item.temp_c + ' C');
              }
              html += '<div class="mon-row"><span class="mon-label">Temperatures</span><span class="mon-val">' + tParts.join(' | ') + '</span></div>';
            }
            box.innerHTML = html;
          } catch (e) {
            box.innerHTML = '<div class="mon-row">Erreur lecture stats</div>';
          }
        }
      };
      xhr.send(null);
    }

    (function initPad() {
      var pad = document.getElementById('pad');
      var lastX = null;
      var lastY = null;
      var moved = false;

      pad.addEventListener('touchstart', function (e) {
        if (e.touches && e.touches.length > 0) {
          lastX = e.touches[0].clientX;
          lastY = e.touches[0].clientY;
          moved = false;
        }
      }, false);

      pad.addEventListener('touchmove', function (e) {
        if (e.preventDefault) { e.preventDefault(); }
        if (e.touches && e.touches.length > 0 && lastX !== null && lastY !== null) {
          var curX = e.touches[0].clientX;
          var curY = e.touches[0].clientY;
          var dx = Math.round((curX - lastX) * 2);
          var dy = Math.round((curY - lastY) * 2);
          lastX = curX;
          lastY = curY;
          if (Math.abs(dx) > 0 || Math.abs(dy) > 0) {
            moved = true;
            sendMove(dx, dy);
          }
        }
      }, false);

      pad.addEventListener('touchend', function () {
        if (!moved) {
          sendCmd('mouse_left');
        }
        lastX = null;
        lastY = null;
      }, false);
    })();
  </script>
</body>
</html>
"""

COMMANDS = {
    "vol_up": ["pactl", "set-sink-volume", "@DEFAULT_SINK@", "+5%"],
    "vol_down": ["pactl", "set-sink-volume", "@DEFAULT_SINK@", "-5%"],
    "mute": ["pactl", "set-sink-mute", "@DEFAULT_SINK@", "toggle"],
    "play_pause": ["playerctl", "play-pause"],
    "next": ["playerctl", "next"],
    "prev": ["playerctl", "previous"],
    "lock": ["loginctl", "lock-session"],
    "mouse_left": ["ydotool", "click", "0xC0"],
    "mouse_right": ["ydotool", "click", "0xC1"],
}


def get_session_env():
    env = os.environ.copy()
    uid = os.getuid()
    runtime_dir = env.get("XDG_RUNTIME_DIR") or f"/run/user/{uid}"
    env["XDG_RUNTIME_DIR"] = runtime_dir
    if "YDOTOOL_SOCKET" not in env:
        env["YDOTOOL_SOCKET"] = f"{runtime_dir}/.ydotool_socket"
    return env


def get_local_ip():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


def run_tool(args):
    env = get_session_env()
    try:
        res = subprocess.run(
            args,
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        if res.returncode != 0:
            err_msg = res.stderr.strip() or res.stdout.strip() or f"exit_code_{res.returncode}"
            print(f"[ERR] {' '.join(args)} -> {err_msg}")
            return jsonify({"ok": False, "error": err_msg}), 500
        return jsonify({"ok": True})
    except FileNotFoundError:
        return jsonify({"ok": False, "error": f"{args[0]}_not_found"}), 500
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/")
def index():
    return HTML_PAGE


@app.route("/cmd")
def cmd():
    action = request.args.get("action", "")
    command = COMMANDS.get(action)
    if command is None:
        return jsonify({"ok": False, "error": "unknown_action"}), 400

    env = get_session_env()
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        if result.returncode != 0:
            err_msg = result.stderr.strip() or f"exit_code_{result.returncode}"
            return jsonify({"ok": False, "error": err_msg}), 500
        return jsonify({"ok": True, "action": action})
    except FileNotFoundError:
        return jsonify({"ok": False, "error": f"{command[0]}_not_found"}), 500
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/mouse")
def mouse():
    if not shutil.which("ydotool"):
        return jsonify({"ok": False, "error": "ydotool_not_found"}), 500
    try:
        dx = int(request.args.get("dx", "0"))
        dy = int(request.args.get("dy", "0"))
    except ValueError:
        return jsonify({"ok": False, "error": "invalid_coords"}), 400
    return run_tool(["ydotool", "mousemove", "--", str(dx), str(dy)])


@app.route("/wheel")
def wheel():
    if not shutil.which("ydotool"):
        return jsonify({"ok": False, "error": "ydotool_not_found"}), 500
    try:
        delta = int(request.args.get("delta", "0"))
    except ValueError:
        return jsonify({"ok": False, "error": "invalid_wheel"}), 400
    if delta == 0:
        return jsonify({"ok": True})
    return run_tool(["ydotool", "mousemove", "--wheel", "--", "0", str(delta)])


@app.route("/type")
def type_text():
    if not shutil.which("ydotool"):
        return jsonify({"ok": False, "error": "ydotool_not_found"}), 500
    text = request.args.get("text", "")
    return send_azerty_text(text)


@app.route("/key")
def key_press():
    if not shutil.which("ydotool"):
        return jsonify({"ok": False, "error": "ydotool_not_found"}), 500
    k = request.args.get("k", "")
    code = EXTENDED_KEY_CODES.get(k)
    if code is not None:
        return send_single_key_code(code)
    combo = COMBO_PRESETS.get(k)
    if combo is not None:
        mods, target_code = combo
        return send_combo_keys(mods, target_code)
    return jsonify({"ok": False, "error": "unknown_key"}), 400


@app.route("/stats")
def stats():
    return jsonify(collect_system_metrics())


if __name__ == "__main__":
    local_ip = get_local_ip()
    port = 8085
    print(f"Interface iPod : http://{local_ip}:{port}")
    app.run(host="0.0.0.0", port=port)
