"""Opens the app on an emulator, walks the screens, saves screenshots and fails on a crash."""
import os, re, subprocess, sys, time
import xml.etree.ElementTree as ET

PKG = "app.undos.dev"
OUT = "shots"


def adb(*args, check=True):
    return subprocess.run(["adb", *args], check=check, capture_output=True).stdout


def nodes():
    adb("shell", "uiautomator", "dump", "/sdcard/ui.xml", check=False)
    xml = adb("exec-out", "cat", "/sdcard/ui.xml", check=False).decode("utf-8", "replace")
    try:
        root = ET.fromstring(xml)
    except ET.ParseError:
        return []
    found = []
    for n in root.iter("node"):
        label = n.get("text") or n.get("content-desc") or ""
        x1, y1, x2, y2 = map(int, re.findall(r"\d+", n.get("bounds")))
        if label and x2 > x1:
            found.append((label, (x1 + x2) // 2, (y1 + y2) // 2))
    return found


def tap(text, wait=2.0):
    for label, x, y in nodes():
        if label.lower().startswith(text.lower()):
            adb("shell", "input", "tap", str(x), str(y))
            time.sleep(wait)
            return True
    print("not found:", text, "| on screen:", [n[0][:40] for n in nodes()])
    return False


def shot(name):
    with open(f"{OUT}/{name}.png", "wb") as f:
        f.write(adb("exec-out", "screencap", "-p"))


TILES = ("Android Auto screen", "Bike data", "Settings", "Permissions", "Your data", "Weather")


def row():
    """The sliding row: the height of any tile that is on screen."""
    for label, _, y in nodes():
        if label in TILES:
            return y
    return None


def open_tile(name):
    for _ in range(8):
        for label, x, y in nodes():
            if label == name and 0 < x < 1080:
                adb("shell", "input", "tap", str(x), str(y))
                time.sleep(3)
                return True
        y = row()
        if y is None:
            adb("shell", "input", "swipe", "500", "1700", "500", "800", "400")
        else:
            adb("shell", "input", "swipe", "900", str(y), "300", str(y), "500")
        time.sleep(1)
    print("tile not reached:", name)
    return False


os.makedirs(OUT, exist_ok=True)
adb("install", "-g", sys.argv[1])
adb("logcat", "-c")
adb("shell", "am", "start", "-n", f"{PKG}/com.reau.app.MainActivity")
time.sleep(8)
shot("01-terms")
tap("Scroll to the end", 4)
tap("I accept", 4)
shot("02-home")
y = row() or 1700
adb("shell", "input", "swipe", "900", str(y), "150", str(y), "300")
time.sleep(2)
shot("03-home-row-slid")
adb("shell", "input", "swipe", "500", "1700", "500", "600", "300")
time.sleep(2)
shot("04-home-scrolled")
missing = []
for i, name in enumerate(["Android Auto screen", "Settings", "Permissions", "Weather"], start=5):
    adb("shell", "am", "force-stop", PKG)
    adb("shell", "am", "start", "-n", f"{PKG}/com.reau.app.MainActivity")
    time.sleep(5)
    if open_tile(name):
        shot(f"{i:02d}-{name.lower().replace(' ', '-')}")
    else:
        missing.append(name)
print("tiles not reached:", missing)
log = adb("logcat", "-d").decode("utf-8", "replace")
crashes = [l for l in log.splitlines() if "FATAL EXCEPTION" in l or "AndroidRuntime: " in l and PKG in l]
open(f"{OUT}/logcat.txt", "w").write(log)
print("crashes:", crashes)
sys.exit(1 if crashes else 0)
