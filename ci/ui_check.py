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


def row_y():
    for label, _, y in nodes():
        if label.startswith("Dash Wi") or label.startswith("Android Auto screen"):
            return y
    return 1400


os.makedirs(OUT, exist_ok=True)
adb("install", "-g", sys.argv[1])
adb("logcat", "-c")
adb("shell", "am", "start", "-n", f"{PKG}/com.reau.app.MainActivity")
time.sleep(8)
shot("01-terms")
tap("Go to the end", 3) or tap("Scroll", 3)
tap("I accept", 4)
shot("02-home")
y = row_y()
adb("shell", "input", "swipe", "900", str(y), "150", str(y), "300")
time.sleep(2)
shot("03-home-row-slid")
adb("shell", "input", "swipe", "500", "1700", "500", "600", "300")
time.sleep(2)
shot("04-home-scrolled")
for i, name in enumerate(["Settings", "Permissions", "Weather"], start=5):
    adb("shell", "am", "force-stop", PKG)
    adb("shell", "am", "start", "-n", f"{PKG}/com.reau.app.MainActivity")
    time.sleep(5)
    for _ in range(5):
        if any(n[0] == name for n in nodes()):
            break
        yy = row_y()
        adb("shell", "input", "swipe", "900", str(yy), "300", str(yy), "400")
        time.sleep(1)
    if tap(name, 3):
        shot(f"{i:02d}-{name.lower()}")
log = adb("logcat", "-d").decode("utf-8", "replace")
crashes = [l for l in log.splitlines() if "FATAL EXCEPTION" in l or "AndroidRuntime: " in l and PKG in l]
open(f"{OUT}/logcat.txt", "w").write(log)
print("crashes:", crashes)
sys.exit(1 if crashes else 0)
