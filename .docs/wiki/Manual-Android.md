# Manual: Android and Touch

FormTxt for Android runs on Android 14 or newer with a 64-bit Arm processor: tablets, Samsung DeX, Chromebooks and phones. It is the same window and engine as the desktop app, running inside the app: the ribbon, menus, documents and AI features work the same way. Install the `formtxt-<version>-android-arm64.apk` from the release when one is offered (the Android build is experimental).

## Layouts

| Device | Layout |
|---|---|
| A wide window (1024dp or more) with a mouse or touchpad, such as DeX or a Chromebook | The desktop layout |
| A tablet (600dp or wider) by touch | Touch-sized menus, ribbon and buttons |
| A phone | One column; the menu row stays and scrolls sideways when it is too narrow |

Resizing a DeX or Chromebook window, rotating a tablet or plugging in a keyboard never reloads the window.

## Opening documents

- From Files, Drive, a mail attachment or any app: FormTxt is offered for `.ftxt`, Word (`.docx`, `.doc`), OpenDocument text (`.odt`), RTF, Markdown, HTML and plain text.
- **Share to FormTxt** works for the same files, and shared text becomes a new document.
- In the app, File > Open or import file uses Android's file picker.

## Saving and exporting

Your documents are kept inside the app. Every download and export (Download As, Export to PDF, the `.ftxt` download) goes through Android's save sheet (`ACTION_CREATE_DOCUMENT`): you choose the place and the name, on the device, an SD card or any cloud provider the device has. There is no system print dialog: Export to PDF and save it, or share it to a print app.

## Agents and AI

- The AI features use the provider set in Preferences, AI, on any form factor. Ollama is reached by its address, on another computer or in Termux.
- The dock opens on its **Termux agents** tab. Claude Code, Codex, OpenCode and Grok Build run inside [Termux](https://termux.dev): the tab checks that Termux is installed, asks for its Run commands in Termux permission with an Allow button, lists the agents Termux has with a Start button each, and explains the two setup steps (the permission, and `allow-external-apps=true` in Termux's settings) when Termux does not answer.

## What stays on the desktop

Terminal tabs inside FormTxt, Chat with Claude Code, Cursor, Antigravity, the `./formtxt mcp` launcher for outside agents, OCR of scanned PDF pages (a scanned PDF keeps its pages as pictures and says why) and printing through the system dialog.

## Related

[[User-Manual]] · [[Android]] (for developers)
