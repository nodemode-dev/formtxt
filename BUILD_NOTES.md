# BUILD_NOTES · formtxt

How FormTxt is built, what each build carries, and the decisions behind it. Rationale for code lives in the HASHOUT logs (`backend/HASHOUT_LOG.md`, `frontend/HASHOUT_LOG.md`, `android/HASHOUT_LOG.md`).

## Desktop (macOS, Windows, Linux)

- `./build_app` (or `build_app.bat`) builds the window, freezes the engine with PyInstaller and runs `tauri build`. FormCompiler builds the releases with `./formtxt desktop build`.
- The main window has no decorations on Linux and Windows (FormTxt draws its own titlebar); on Linux `titlebar.json` in the app's config folder can ask for the desktop's titlebar. macOS keeps its titlebar and uses the global menu bar only.

## Android (since 0.41.0)

- `setup/build_android [version]` writes `release-dist/formtxt-[version]-android-arm64.apk`: the frontend build, the Android wheels nobody publishes (`setup/android_wheels.py`, pydantic-core), FormSlot for `aarch64-linux-android`, the engine and its resources staged for Chaquopy, the APK's notices (`setup/notices_android.py`), then Gradle.
- Versions: AGP 8.13.2, Kotlin 2.2.21, Chaquopy 17.2.0 with Python 3.13, Gradle 8.14.3, NDK 28.2.13676358, Java 17; `minSdk 34`, `targetSdk 35`, `compileSdk 35`, ABI `arm64-v8a`; application id `ai.nodemode.formtxt`.
- Signing: the family release key when `FORMAI_ANDROID_KEYSTORE`, `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD` are set (the `FORMPDF_ANDROID_*` names are fallbacks), the debug key otherwise.
- What Android cannot run is left out and says so: terminal tabs (agents run in Termux), OCR of scanned PDFs (no onnxruntime build for Android), Cursor and Antigravity.

## FormSlot licence decision (owner, plan Q29)

FormSlot keeps GPL-3.0. It ships inside the Android APK as its own program (`lib/arm64-v8a/libformslot.so`), which FormTxt's engine starts as a separate process and talks to over MCP on stdio only; it is never linked into FormTxt. The APK's notices and `NOTICE.md` say: "The FormSlot code in Android builds of this app is licensed under GPL-3.0. Source: https://github.com/nodemode-dev/formslot". FormTxt's own licence (Apache-2.0) is unchanged. This is the owner's explicit decision and the one exception to keeping GPL code out of distributed builds. Desktop builds do not carry FormSlot.

## Keys

Provider keys and passwords go to the system keychain where there is one; otherwise to an encrypted file (AES-256-GCM) in the data folder's `secrets/`, whose key is kept in the Android Keystore on Android and in `secrets/.store-key` on a desktop without a keychain. No key is kept only in memory.
