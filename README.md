# wabot — WhatsApp Web auto-responder

A desktop automation bot that reads incoming **WhatsApp Web** messages and replies
automatically. Instead of using an official API, it drives the WhatsApp Web window
the way a human would — it *looks* at the screen, finds UI elements by image
recognition, copies the message through the clipboard, decides on a reply with
fuzzy string matching, and types it back.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Platform](https://img.shields.io/badge/platform-desktop-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

> ⚠️ **Note:** This is a learning / portfolio project exploring GUI automation and
> computer-vision-based screen scraping. See [Limitations & disclaimer](#limitations--disclaimer).

---

## Features

- 🖼️ **Vision-based UI navigation** — finds the message box, search field, new-message
  indicator and buttons by matching template images on screen (`pyautogui`), so it
  needs no access to WhatsApp internals.
- 📋 **Clipboard message capture** — selects and copies the incoming message using
  `pynput` mouse control and reads it via `pyperclip`.
- 🧠 **Fuzzy reply matching** — compares the message against known phrases with
  `fuzzywuzzy` (Levenshtein distance), so small typos still match the right reply.
- ⏰ **Scheduled messages** — sends a one-off message at a chosen time via `pywhatkit`.
- 🧭 **Contact search & selection** — opens WhatsApp search, types a query, and opens
  a conversation, or selects a contact directly by a template image.
- 🖥️ **Simple CLI menu** — pick an action from the terminal; no code editing required to run.

---

## How it works

The bot never talks to WhatsApp's servers directly. It automates the **desktop UI**:

1. **See** — `pyautogui.locateOnScreen()` scans the screen for a template image (e.g.
   the paperclip 📎 icon) and returns its coordinates. UI elements are located
   *relative* to these anchors.
2. **Act** — the mouse and keyboard are driven programmatically to click the message,
   copy it, and later type the reply.
3. **Read** — the copied text is pulled off the clipboard with `pyperclip`.
4. **Decide** — `responses.response()` scores the text against known phrases with
   `fuzzywuzzy.token_sort_ratio`; the first phrase above the threshold wins.
5. **Reply** — `pyautogui.typewrite()` types the chosen response back into the chat.

### Architecture

```mermaid
flowchart LR
    U([Contact]) -->|sends message| WA[WhatsApp Web window]

    subgraph Bot["wabot (Python)"]
        direction TB
        M[main.py<br/>WhatsApp class]
        R[responses.py<br/>fuzzy matcher]
        M <--> R
    end

    WA -->|screen pixels| M
    M -->|locateOnScreen<br/>template match| T[(assets/templates<br/>green_dot, paperclip,<br/>find, x, back)]
    T --> M
    M -->|clipboard| CB[(system clipboard)]
    CB --> M
    M -->|typewrite reply| WA
    WA -->|delivers reply| U
```

### Message-to-reply flow

```mermaid
sequenceDiagram
    participant C as Contact
    participant W as WhatsApp Web
    participant B as main.py
    participant R as responses.py

    C->>W: sends a message
    B->>W: locate message (paperclip anchor)
    B->>W: triple-click + copy to clipboard
    W-->>B: message text
    B->>R: response(message)
    R->>R: fuzzy-match vs known phrases
    R-->>B: best reply
    B->>W: typewrite(reply)
    W-->>C: reply delivered
```

### Reply decision logic

`responses.py` walks a list of known phrases and returns the reply for the first one
whose fuzzy similarity to the message exceeds the threshold; otherwise it falls back
to a default.

```mermaid
flowchart TD
    A[incoming message] --> L[lowercase it]
    L --> H{ratio ~ 'hvala' &gt; 50?}
    H -->|yes| H1["'nistaa :)'"]
    H -->|no| B{ratio ~ 'srecan rodjendan' &gt; 50?}
    B -->|yes| B1["'hvalaa'"]
    B -->|no| S{ratio ~ 'sta radis' &gt; 50?}
    S -->|yes| S1["'nista, ti'"]
    S -->|no| C{ratio ~ 'cao' &gt; 50?}
    C -->|yes| C1["'Caoo'"]
    C -->|no| D[default: 'pozz']
```

---

## Project structure

```
wabot/
├── README.md
├── requirements.txt
├── LICENSE
├── src/
│   ├── main.py            # WhatsApp automation class + CLI entry point
│   └── responses.py       # fuzzy phrase-matching reply logic
└── assets/
    └── templates/         # UI template images used for on-screen matching
        ├── green_dot.png  # new-message indicator
        ├── paperclip.png  # attachment icon (anchor for the input box)
        ├── find.png       # search icon
        ├── x.png          # close button
        ├── x_s.png        # small close button
        └── back_s.png     # back button
```

---

## Installation

Requires **Python 3.9+** and a desktop with WhatsApp Web open in a browser.

```bash
git clone https://github.com/miksipiksic/wabot.git
cd wabot

python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

> On Linux, `pyautogui` also needs `scrot` and `python3-tk`. On macOS, grant the
> terminal **Accessibility** and **Screen Recording** permissions.

---

## Usage

1. Open **WhatsApp Web** in your browser and keep the window visible and unobstructed.
2. Run the bot:

   ```bash
   python src/main.py
   ```

3. Choose an action from the menu:

   ```
   WhatsApp bot
     1) Reply to the newest message in the open chat
     2) Search a contact and send a message
     3) Schedule a timed message
     q) Quit
   ```

The bot waits ~2 seconds after start so you can bring the WhatsApp Web window to the
foreground before automation begins.

---

## Configuring replies

Auto-replies are defined in `src/responses.py`. Each rule is a known phrase, a
similarity threshold, and the reply to send. To add or change a reply, edit the
`response()` function:

```python
def response(input_message):
    message = input_message.lower()

    if fuzz.token_sort_ratio(message, 'hvala') > 50:
        return 'nistaa :)'
    elif fuzz.token_sort_ratio(message, 'cao') > 50:
        return 'Caoo'
    # ... add your own phrase → reply rules here ...
    else:
        return 'pozz'   # default reply
```

Because matching is fuzzy, minor typos and word-order differences still match
(`token_sort_ratio` normalizes word order before comparing).

---

## Limitations & disclaimer

- **Resolution / theme dependent.** Template matching is tied to the screen size,
  browser zoom, and WhatsApp light/dark theme the templates were captured in. On a
  different setup you may need to recapture the images in `assets/templates/`.
- **Foreground automation.** The bot controls the real mouse and keyboard, so the
  machine can't be used for anything else while it runs.
- **Not an official integration.** It does not use the WhatsApp Business API. Automating
  a personal WhatsApp account may conflict with WhatsApp's Terms of Service — use it
  responsibly, on your own account, for personal experimentation only.

---

## Tech stack

| Purpose | Library |
|---|---|
| Screen recognition & input | [`pyautogui`](https://pyautogui.readthedocs.io/) |
| Precise mouse control | [`pynput`](https://pynput.readthedocs.io/) |
| Clipboard access | [`pyperclip`](https://pypi.org/project/pyperclip/) |
| Fuzzy string matching | [`fuzzywuzzy`](https://pypi.org/project/fuzzywuzzy/) + `python-Levenshtein` |
| Scheduled messages | [`pywhatkit`](https://pypi.org/project/pywhatkit/) |

---

## License

Released under the [MIT License](LICENSE).
