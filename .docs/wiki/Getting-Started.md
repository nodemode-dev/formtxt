# Getting Started

There are two ways to use FormTxt: install the desktop app, or run the web window and the engine from this repository.

## Download the desktop app

| Platform | Where |
|---|---|
| macOS, Windows, Linux | The README's Download table (`https://formai.tools/get/formtxt/<platform>`), or the FormTxt releases on formcompiler |
| Android 14 or later, 64-bit Arm | The `formtxt-<version>-android-arm64.apk` asset of the release, when formcompiler's experimental Android extra produced one · see [[Android]] |

Updates come through FormPortal or a new download; FormTxt does not update itself.

## Requirements for running from source

- Python 3.12 or newer (`backend/oc_install` picks the newest of 3.14, 3.13, 3.12)
- Node 20.19 or newer (CI uses Node 22)
- For the desktop app: Rust and the Tauri prerequisites of your system (`./formtxt install-desktop` checks them)

## macOS and Linux

```sh
git clone git@github.com:nodemode-dev/formtxt.git
cd formtxt
./formtxt_oc_install      # setup/install_all: backend venv and frontend packages
./formtxt                 # setup/boot_all: engine on 127.0.0.1:8210, window on http://localhost:5210
```

`./formtxt` prints the window's address with a one-time claim code (`#claim=`), which lets that browser tab become the FormTxt window. Open that exact address. Without a terminal there is no claim code; open the app instead.

Environment: `FORMTXT_UI_PORT`, `FORMTXT_ENGINE_PORT` and `FORMTXT_DATA_DIR` (default `~/FormTxt`) change the ports and the library folder. `backend/oc_install` installs `backend/requirements_macos.txt` on a Mac and `backend/requirements.txt` elsewhere.

## Windows

```bat
formtxt_oc_install.bat
formtxt.bat
```

`formtxt.bat` takes the same subcommands as `./formtxt` (boot, install, backend, frontend, build, cli, report, mcp, agents, mcpb, install-desktop, freeze, desktop build).

## The `./formtxt` commands

| Command | What it does |
|---|---|
| `./formtxt` or `./formtxt boot` | Engine (8210) and window (5210) together |
| `./formtxt install` | Install backend and frontend |
| `./formtxt backend`, `./formtxt frontend` | One side only |
| `./formtxt build` | Production build of the window into frontend/dist (`setup/build_frontend`) |
| `./formtxt install-desktop` | Install PyInstaller and check the Tauri toolchain |
| `./formtxt freeze` | Freeze the engine into the desktop app's sidecar (`setup/freeze_backend`) |
| `./formtxt desktop dev` | The Tauri desktop shell against the engine |
| `./formtxt desktop build` | Window, frozen engine and bundle (`setup/desktop_build`) |
| `./formtxt cli list`, `cli describe <id>`, `cli run <id> key=value` | The command catalogue from a terminal; `run` needs the window open |
| `./formtxt report run template=<id> db=<path> sql=<select> out=<file>` | A mail-merge report from SQLite to PDF, `.docx` or `.ftxt`, no window needed |
| `./formtxt run mcp` | FormTxt over MCP's stdio transport (`mcp` does the same; `run mcp --check` says whether it answers) |
| `./formtxt agents sync`, `agents check`, `agents install` | Mirror skills, check the kit, register FormTxt with agent clients |
| `./formtxt mcpb check`, `mcpb build DIR` | Validate or build the Claude Desktop extension |
| `./formtxt clean [--all]` | Remove build output (`--all` also venv and `node_modules`) |
| `./formtxt icons --check` | Fail when anything draws a sparkle icon |

## Build the desktop app locally

`./build_app` (or `build_app.bat` on Windows) does everything: tools check, installs, the window, the frozen engine with its fonts, dictionaries and WordNet data, and `tauri build`. Flags: `--no-install` (macOS: leave the app where it is), `--install` (Linux: install the `.deb` with apt), `--open`, `--clean`. It logs to `build_app.log`. Bundles land under src-tauri/target/release/bundle.

## The offline demos

`demo/index.html` (a report under review), `demos/paper/index.html` and `demos/newsletter/index.html` open from `file://` and run the real window; what needs the engine says so. `npm run demo` in `frontend` rebuilds them.

## Related

[[Architecture]] · [[Development-Workflow]] · [[Troubleshooting]]
