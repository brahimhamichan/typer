<p align="center">
  <img src="media/icon.png" width="128" alt="Typer icon" />
</p>

<h1 align="center">Typer</h1>

<p align="center">Types any text into the focused field as if you were hitting the keys.</p>

<p align="center">
  <img alt="Platform" src="https://img.shields.io/badge/platform-macOS-black?logo=apple" />
  <img alt="Raycast" src="https://img.shields.io/badge/Raycast-extension-FF6363?logo=raycast&logoColor=white" />
  <img alt="Tinycast" src="https://img.shields.io/badge/Tinycast-compatible-6E6BFF" />
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white" />
  <img alt="Swift" src="https://img.shields.io/badge/helper-Swift-F05138?logo=swift&logoColor=white" />
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green" />
</p>

## Why

Some fields block paste (remote desktops, VMs, web consoles, password prompts, kiosks). Typer sends real keystrokes instead.

## Usage

1. Click into the field you want to fill.
2. Open **Typer**, paste your text.
3. Press <kbd>⌘</kbd><kbd>↵</kbd> — the launcher closes and the text is typed out.
4. Press <kbd>Esc</kbd> at any time to stop.

| Speed | Delay per key |
|---|---|
| Human (default) | ~60–90 ms |
| Fast | ~20–30 ms |
| Instant | ~5 ms |

Newlines press Return and tabs press Tab. Unicode and emoji are supported.

## Install

Requires Node.js and Xcode Command Line Tools (`swiftc`).

```sh
git clone https://github.com/brahimhamichan/typer.git && cd typer
npm install
npm run build:helper   # compiles the universal Swift typing helper
npm run build          # outputs to ~/.config/raycast/extensions/typer
```

- **Raycast:** `npm run dev` or import the folder.
- **Tinycast:** Extensions → *Import from Raycast*.

Grant your launcher **Accessibility** access (System Settings → Privacy & Security → Accessibility) so it can post keystrokes.

## Tinycast Custom Command

Tinycast 0.23.0 drops Raycast-style extensions. The same helper also runs as a Custom Command, which works on 0.22.0 and is still supported in 0.23.0:

```sh
python3 tinycast/install.py   # --dry-run prints the command without installing
```

It copies the script and helper to `~/.local/share/typer`, backs up Tinycast's preferences there, adds the **Typer** command and restarts Tinycast. Other commands and settings are kept.

1. Copy your text and click into the field you want to fill.
2. Open Tinycast, find **Typer** and press <kbd>↵</kbd> to type the clipboard. To type something else, press <kbd>Tab</kbd> first and enter it in the text field; line breaks survive pasting.
3. Press <kbd>Esc</kbd> to stop.

Custom Commands can't show a full-colour icon. For Typer's own icon, run `tinycast/build-app.sh`: it builds a small `Typer.app` that types the clipboard, and needs its own Accessibility permission.

The optional **Speed** field takes `human` (default), `fast` or `instant`. If you reopen Tinycast soon after a run, the fields may still hold the last text; press <kbd>Tab</kbd> and paste to replace it.

## How it works

The extension hands your text to a tiny Swift helper (`helper/typer.swift`) that posts `CGEvent` key events to the frontmost app, adding slight timing jitter. It polls the Escape key every few milliseconds to cancel.

## License

[MIT](LICENSE) © Brahim Hamichan
