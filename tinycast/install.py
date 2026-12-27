#!/usr/bin/env python3
"""Installs Typer as a Tinycast Custom Command, keeping every other command and setting. Restarts Tinycast.

Pass --dry-run to print the resulting command without changing anything."""
import json, plistlib, shutil, subprocess, sys, time, uuid
from pathlib import Path

DOMAIN = "com.abueammar.tinycast"
REPO = Path(__file__).resolve().parent.parent
# Not Tinycast's own extensions folder: newer versions can delete that.
TARGET = Path.home() / ".local/share/typer"
STAGED = Path.home() / "Library/Caches" / DOMAIN / "Updates/expanded"
RUN = '"$HOME/.local/share/typer/type-text" "$1" "$2"'

# Quits like the app's own Quit; relaunches as a login item would, so the launcher doesn't pop up.
QUIT = f"""ObjC.import("AppKit");
$.NSRunningApplication.runningApplicationsWithBundleIdentifier("{DOMAIN}").js.forEach(a => a.terminate)"""
RUNNING = f"""ObjC.import("AppKit");
$.NSRunningApplication.runningApplicationsWithBundleIdentifier("{DOMAIN}").js.map(a => a.processIdentifier).join(" ")"""
LAUNCH = f"""ObjC.import("AppKit");
const code = s => [...s].reduce((n, c) => n * 256 + c.charCodeAt(0), 0), D = $.NSAppleEventDescriptor;
const event = D.appleEventWithEventClassEventIDTargetDescriptorReturnIDTransactionID(code("aevt"), code("oapp"), $(), -1, 0);
event.setParamDescriptorForKeyword(D.descriptorWithEnumCode(code("lgit")), code("prdt"));
const config = $.NSWorkspaceOpenConfiguration.configuration, space = $.NSWorkspace.sharedWorkspace;
config.activates = false; config.appleEvent = event;
space.openApplicationAtURLConfigurationCompletionHandler(
  space.URLForApplicationWithBundleIdentifier("{DOMAIN}"), config, $());
delay(2)"""


def jxa(script):
    return subprocess.run(["osascript", "-l", "JavaScript", "-e", script], capture_output=True, text=True, check=True).stdout.strip()


def preferences():
    raw = subprocess.run(["defaults", "export", DOMAIN, "-"], capture_output=True, check=True).stdout
    return raw, plistlib.loads(raw)


def merged(prefs):
    commands = json.loads(prefs.get("customCommands", b"[]"))
    old = next((c for c in commands if c["name"].casefold() == "typer"), None)
    if old and "typer/type-text" not in old["command"]:
        sys.exit('A different custom command named "Typer" exists; rename it first.')
    # An existing Typer keeps its id, and with it any shortcut, alias or favorite.
    ours = {**(old or {"id": str(uuid.uuid4()).upper(), "isEnabled": True, "showsInRootSearch": True}),
            "name": "Typer", "command": RUN, "iconSymbol": "keyboard.fill",
            "arguments": [{"name": "Text or clipboard", "isOptional": True}, {"name": "Speed", "isOptional": True}],
            "loadsShellEnvironment": False, "requiresConfirmation": False, "showsConfirmation": True, "showsOutput": False}
    return [ours if c is old else c for c in commands] + ([] if old else [ours])


_, prefs = preferences()
if "--dry-run" in sys.argv:
    sys.exit(print(json.dumps(merged(prefs), indent=2)))
merged(prefs)  # fail before touching anything
if STAGED.exists():
    sys.exit("A Tinycast update is staged and would install on quit. Relaunch Tinycast yourself, then run this again.")

TARGET.mkdir(parents=True, exist_ok=True)
for source in (REPO / "tinycast/type-text", REPO / "assets/typer-helper"):
    shutil.copy2(source, TARGET / source.name)
    (TARGET / source.name).chmod(0o755)

was_running = bool(jxa(RUNNING))
jxa(QUIT)
deadline = time.time() + 20
while jxa(RUNNING):  # a running Tinycast would overwrite the edit
    if time.time() > deadline:
        sys.exit("Tinycast did not quit; its settings were not changed.")
    time.sleep(0.3)
time.sleep(1)

try:
    raw, prefs = preferences()  # read again: Tinycast saves on quit
    backup = TARGET / f"tinycast-preferences-{time.strftime('%Y%m%d-%H%M%S')}.plist"
    backup.write_bytes(raw)
    backup.chmod(0o600)
    data = json.dumps(merged(prefs), ensure_ascii=False).encode()
    subprocess.run(["defaults", "write", DOMAIN, "customCommands", "-data", data.hex()], check=True)
    subprocess.run(["defaults", "write", DOMAIN, "customCommandsEnabled", "-bool", "true"], check=True)
finally:
    if was_running:
        jxa(LAUNCH)
print(f"Installed. Preferences backup: {backup}")
