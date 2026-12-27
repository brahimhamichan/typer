// Types text as keystrokes into the frontmost app; stops when Escape is pressed.
// As a command it reads stdin; inside Typer.app it types the clipboard.
import Cocoa

let inApp = Bundle.main.bundleIdentifier != nil
if inApp {
  NSApplication.shared.finishLaunching()
  // Without this permission macOS drops keystrokes silently, so ask for it instead.
  let prompt = [kAXTrustedCheckOptionPrompt.takeUnretainedValue() as String: true] as CFDictionary
  if !AXIsProcessTrustedWithOptions(prompt) {
    RunLoop.current.run(until: Date() + 2) // exiting at once can drop the request before macOS shows it
    exit(1)
  }
}

let text = inApp
  ? NSPasteboard.general.string(forType: .string) ?? ""
  : String(data: FileHandle.standardInput.readDataToEndOfFile(), encoding: .utf8) ?? ""
if inApp && text.isEmpty { NSSound.beep(); usleep(300_000) }
let delay = UInt32((Double(CommandLine.arguments.dropFirst().first ?? "") ?? (inApp ? 0.06 : 0.02)) * 1_000_000)
let source = CGEventSource(stateID: .hidSystemState)
let escape: CGKeyCode = 53

func stopIfEscapePressed() {
  if CGEventSource.keyState(.combinedSessionState, key: escape) { print("cancelled"); exit(2) }
}

// Sleeps in 5 ms steps, checking Escape at each one so a quick tap is never missed.
func pause(_ microseconds: UInt32) {
  var left = microseconds
  while left > 0 {
    stopIfEscapePressed()
    let step = min(left, 5_000)
    usleep(step)
    left -= step
  }
  stopIfEscapePressed()
}

func post(_ char: Character) {
  if char == "\n" || char == "\r" || char == "\r\n" { return key(36) }
  if char == "\t" { return key(48) }
  let utf16 = Array(String(char).utf16)
  for down in [true, false] {
    let e = CGEvent(keyboardEventSource: source, virtualKey: 0, keyDown: down)
    e?.keyboardSetUnicodeString(stringLength: utf16.count, unicodeString: utf16)
    e?.post(tap: .cghidEventTap)
  }
}

func key(_ code: CGKeyCode) {
  CGEvent(keyboardEventSource: source, virtualKey: code, keyDown: true)?.post(tap: .cghidEventTap)
  CGEvent(keyboardEventSource: source, virtualKey: code, keyDown: false)?.post(tap: .cghidEventTap)
}

pause(250_000) // let the launcher hand focus back to the target field
for char in text {
  post(char)
  pause(delay + UInt32.random(in: 0...(delay / 2 + 1))) // slight jitter feels human
}
print("done")
