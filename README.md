# Human Typing Automation

A Windows desktop application that types supplied text naturally into the currently focused input area.

## Installation

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
py -m pip install -r requirements.txt
python main.py
```

## Usage

1. Enter or load text.
2. Configure completion duration, humanization, and countdown.
3. Place the cursor in the target input field.
4. Activate from the app or use the configured global shortcut.
5. Use F9 to pause/resume and Escape to stop while typing.

## Windows executable

```powershell
py -m pip install pyinstaller
pyinstaller --noconsole --name HumanTypingAutomation main.py
```

The executable is created in `dist\HumanTypingAutomation`.

## Notes

- Emergency controls are global while the automation is active.
- Password fields cannot be detected reliably on every application.
- Some Unicode characters and keyboard-layout-dependent symbols may require an installed font and keyboard layout.
- The app deliberately never pastes text.

# TypingBot
