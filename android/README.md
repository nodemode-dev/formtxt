# FormTxt for Android

FormTxt on Android tablets, Samsung DeX, Chromebooks and other large-screen Android devices, and on phones. It is the same window and the same engine as the desktop app, so the ribbon, the menus, the documents and the AI features work the same way.

## How it works

| Part | What it is |
| --- | --- |
| Engine | `backend/` unchanged, run inside the app by Chaquopy (Python 3.13). `backend/formtxt_android.py` starts it on `127.0.0.1` at a free port, in a thread of the app's own process. |
| Window | `frontend/dist`, served by the engine and shown in an Android WebView. |
| Window key | The engine hands its key to the app, which gives it only to pages from the engine's own address (a document-start script limited to that origin), as the desktop shell does. Other apps on the device cannot use the engine without it. |
| Shell | `app/src/main/java/ai/nodemode/formtxt/`: `MainActivity` (the WebView, opening and sharing files in, saving and sharing exports), `Engine` (starts Python once per process), `Files`, `Termux` and `EngineProvider` (the family's shared files). |
| Packages | `backend/requirements_android.txt`. Pillow, lxml, cryptography and cffi come from Chaquopy's repository, pypdfium2 from PyPI, pydantic-core is built by `setup/android_wheels.py`, the rest are pure Python. |
| FormSlot | Built for `aarch64-linux-android` from its own repository and carried as `lib/arm64-v8a/libformslot.so`, its own program, which the engine starts and talks to over MCP on stdio. GPL-3.0, never linked into FormTxt. |

The engine's data lives in the app's private storage (`files/FormTxt`), with the same folders as `~/FormTxt` on a computer.

## What Android adds

- Open a document from Files, Drive, a mail attachment or any app: FormTxt is offered for `.ftxt`, Word (`.docx`, `.doc`), OpenDocument text (`.odt`), RTF, Markdown, HTML and plain text, and Share to FormTxt works for the same files and for shared text, which becomes a new document.
- Downloads and exports (Download As, Export to PDF, the `.ftxt` download) go through Android's own save sheet, so a file can go to the device, an SD card or any cloud provider the device has.
- Resizing a DeX or ChromeOS window, rotating a tablet or plugging in a keyboard never reloads the window.
- The window knows its form factor: before its first script runs, the app sets `window.__FORM_PLATFORM__ = {os: "android", form}`, where form is `desktop` (at least 1024 dp wide with a mouse or touchpad), `tablet` (at least 600 dp) or `phone`, and fires `form-platform` when that changes. Desktop keeps the desktop layout, tablet gets touch-sized menus, ribbon and buttons, phone gets one column. The window's own menu row shows on every form factor.
- The agent dock opens on its Termux agents tab; the AI panel and every AI feature use the provider set in Preferences, AI, on any form factor.

## Agents through Termux

Claude Code, Codex, OpenCode and Grok Build run on the device inside [Termux](https://termux.dev). The Termux agents tab:

1. checks that Termux is installed;
2. asks for Termux's Run commands in Termux permission (`com.termux.permission.RUN_COMMAND`) with an Allow button;
3. asks Termux, with a background `RUN_COMMAND` whose answer returns through a pending intent, which of `claude`, `codex`, `opencode` and `grok` it has, and lists only those with a Start button; each starts in a new Termux session;
4. when Termux does not answer, shows the two setup steps: the permission, and `allow-external-apps=true` in `~/.termux/termux.properties`.

Ollama is reached by its address as a provider (Preferences, AI, Ollama), on another computer or in Termux. Cursor and Antigravity have no Android build and never appear.

## Other Form apps

`EngineProvider` answers other Form apps signed with the same key (`content://ai.nodemode.formtxt.engine/engine`: the engine's address, its key and `/mcp`) while the engine runs. No custom permission is declared, so every Form APK installs beside the others. With debug keys it answers nothing.

## What stays on the desktop

Terminal tabs inside FormTxt, Chat with Claude Code, Cursor, Antigravity, the stdio MCP launcher for outside agents, OCR of scanned PDF pages and printing through the system dialog need programs or features Android does not have here. Terminal tabs say so; a scanned PDF keeps its pages as pictures and says why. Export to PDF and save it, or share it to a print app, instead of printing.

## Build

```bash
setup/build_android 0.41.0
```

It needs Java 17 or newer, the Android SDK (`ANDROID_SDK_ROOT`), Node 22, Python 3.13 as `python3.13`, Rust with the `aarch64-linux-android` target and a FormSlot checkout (`FORMSLOT_SRC`, default `../formslot`, cloned when missing); it installs NDK 28.2 unless `NDK_HOME` names one. The result is `release-dist/formtxt-<version>-android-arm64.apk`, signed with the family's release key when `FORMAI_ANDROID_KEYSTORE` (a path), `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD` are set, and with Android's debug key otherwise. FormPDF's `FORMPDF_ANDROID_*` names still work as fallbacks.

## Requirements

- Android 14 (API 34) or newer, 64-bit Arm (`arm64-v8a`): Samsung DeX, Arm tablets and phones, and Arm Chromebooks.
- Android System WebView recent enough to run start-of-document scripts. An older one gets a message asking to update it.
