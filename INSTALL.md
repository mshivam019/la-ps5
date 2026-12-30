# Install Link's Awakening (2019) on PS5

**You do not need M.2 storage, a wired LAN cable or PS5 Upload specifically.**
You need a homebrew-capable PS5 with compatible native-title support and enough
space at your chosen installation location. Keep your existing jailbreak/loader.

## Game files for PPSA99670

The game needs a folder named `extracted/`, made from your own game on a computer.
There are two separate downloads, and **the first one creates the files the second one asks for**:

1. **Convert your game** with [Links-Awakening-PS5-v0.1.2-setup-linux.zip](https://github.com/mshivam019/la-ps5/releases/download/v0.1.2/Links-Awakening-PS5-v0.1.2-setup-linux.zip).
   This is the only thing that creates `game.la`. An NSP extractor alone is not enough.
2. **Optional: PS5-Install-Helper** only checks and arranges the finished `extracted/`
   folder. It cannot read an NSP. You can skip it and copy the folder yourself.

### Step 1: convert your game

You need:

- your own **Switch version 1.0.0 base-game NSP** (not an update, not another version);
- your own `prod.keys`;
- about 35 GB of free space;
- Linux x86-64. **On Windows 10/11, use WSL2 with Ubuntu** (run `wsl --install -d Ubuntu-24.04`
  in PowerShell as administrator, restart, then open Ubuntu). **There is no macOS
  converter**; on a Mac use an x86-64 Linux or Windows computer.

In the Linux or Ubuntu terminal:

```sh
sudo apt update
sudo apt install python3 python3-venv clang lld llvm unzip
mkdir -p ~/la && cd ~/la
unzip /path/to/Links-Awakening-PS5-v0.1.2-setup-linux.zip
cd "$(dirname "$(find . -name setup.sh | head -n 1)")"
sh setup.sh --nsp /path/to/base-game.nsp --keys /path/to/prod.keys --output ~/la/ready/PPSA99670
```

In WSL, your Windows `C:` drive is `/mnt/c`. A file in Downloads is, for example,
`/mnt/c/Users/YourName/Downloads/base-game.nsp`. Put quotes around paths with spaces.

When it finishes, `~/la/ready/PPSA99670/extracted/` contains `game.la`, `exefs/`,
`romfs/` and `romfs.bin`. From WSL, run `cd ~/la/ready && explorer.exe .` to open it in Windows.
More detail: [the converter instructions](ps5/README.md).

### Step 2: copy it to the PS5

Put them **inside the installed PPSA99670 folder**, at:

```text
PPSA99670/extracted/
```

## Choose where to install

Use the folder selected by your **existing native-title loader or ProsperoStore**.
Internal storage is an option: a loader that scans `/data/homebrew` can use
`/data/homebrew/PPSA99670`. M.2 and USB locations depend on your loader and settings;
copy to the path it actually uses. `/mnt/ext1` is an M.2 example, not a requirement.
For a store installation, find the existing `PPSA99670` folder before adding data;
do not make a second copy on another drive and expect the store app to see it.

PS5 Upload is optional. Ethernet is optional. With FTP, a PC and PS5 on the same
home Wi-Fi network can transfer files; enter the PS5's current IP and the port
shown by its FTP server. No changes to internet sharing or router settings are
part of this setup. With USB, use your console file manager to copy from the USB
drive to the installed title folder. Loader/firmware/file-manager support varies;
not every loader can run titles directly from every USB format or path.

## Already installed from ProsperoStore?

**Easier optional setup:** download [PS5-Install-Helper-v1.2.0.zip](https://github.com/mshivam019/la-ps5/releases/download/v0.1.2/PS5-Install-Helper-v1.2.0.zip), then:

1. Open **Store-Setup-Windows.cmd** on Windows, or run `sh store-setup.sh` on Linux/macOS.
2. Choose the `extracted/` folder **created in step 1** (not your NSP), then an output location on your computer or USB drive.
3. Wait for **READY**. Copy the contents of the finished `PPSA99670` folder into your existing store-installed title folder, after saving and closing the game.

This download already knows which game you selected. It asks for no title ID,
app ZIP, console IP or M.2 path. Preparation and validation run together, then
it opens the ready folder. Existing output is preserved; another run makes a new
numbered folder. A manifest and validation report stay beside the title folder.
The generated folder is a **game-data overlay**, for the app already installed
from the store. It does not compile private modules or convert raw N64 ROMs;
the game-specific input requirements above still apply.

Python 3.9+ is still needed. Windows/macOS use their system file pickers;
Linux uses Zenity/KDialog when available, otherwise text prompts work. Use
`python3 store-setup.py --text` if you prefer prompts. File transfer remains
separate and can use your preferred method. No console connection is made.

**Manual copying also works:**

1. Save and close the game.
2. Find the installed `PPSA99670` folder. It contains `eboot.bin` and `sce_sys/`.
3. Add **only the game files described above**, at the specified relative path.
4. Start the existing home-screen tile. Do not reinstall the app to add game files.

## Installing manually, including without a network

1. Download **PPSA99670.zip** from the release. It is a precompiled PS5 app, not
   source code. Unpack the whole `PPSA99670` folder, including `sce_sys/icon0.png`
   and `sce_module/` when present. Windows/Linux installer ZIPs contain the same
   app under `output/PPSA99670`.
2. Add your game files at the path shown above.
3. Copy the completed title folder using either ordinary FTP over Wi-Fi/Ethernet,
   or a USB drive plus your console file manager. A supported USB filesystem with
   enough space for the largest file is needed; FAT32 cannot hold files >=4 GiB.
4. Put it in a location your existing native-title loader scans, then refresh,
   mount or register it using that loader. Copying files and registering a title
   are separate steps; FTP and the helper do not register it automatically.

For offline use, download the app and any game-preparation tools first. A local
prepared USB folder does not install itself just by plugging the drive in.

## Optional common file helper

[Download PS5-Install-Helper-v1.2.0.zip](https://github.com/mshivam019/la-ps5/releases/download/v0.1.2/PS5-Install-Helper-v1.2.0.zip).
It runs on a computer with **Python 3.9+**, uses only the standard library, and
needs no PS5 SDK, PS5 Upload or extra Python packages. The game-specific converter
requirements above still apply. Manual copying does not require this helper.

Double-click **Prepare-Files-Windows.cmd**, or run `sh prepare-files.sh` on
Linux/macOS, then answer the prompts. Select the existing prepared game data,
and optionally an app ZIP if it is not already installed. Choose a new output
folder on your computer or USB drive.

**Preparation and transfer are separate files.** `prepare-files.py` never contacts
the console; game-module compilation remains in the matching game setup bundle.
It creates a normal `PPSA99670/` folder with the correct layout and
checks copied files with SHA-256. Copy the **contents** of that folder
into the installed title folder; do not nest `PPSA99670` inside another `PPSA99670`.
Personal saves are excluded. A shipped default configuration needed by a fresh
app may be included; FTP preserves existing configuration even with --replace-existing.
It accepts data from an older prepared folder without requiring recompilation;
keep generated game modules matched to the app/setup release that created them.

Command-line example (change the paths):

```sh
python3 prepare-files.py --title PPSA99670 --game "/path/to/prepared/PPSA99670" --output "/path/to/USB-or-local-output"
```

Add `--app "/path/to/PPSA99670.zip"` for a complete app-plus-game staging folder.
Add `--check` to validate inputs and see the plan before copying.

### Check the finished folder before copying

Preparation now writes **MANIFEST-PPSA99670.json** beside the `PPSA99670/`
folder. Keep it: it records each selected file's size and SHA-256 from the original
preparation. The manifest and copy instructions stay outside the title folder;
copy only the app/game folder to the PS5.

Double-click **Validate-Files-Windows.cmd**, or run `sh validate-files.sh`, and
choose your prepared folder. The validator works offline and only reads files.
For a complete app-plus-game folder:

```sh
python3 validate-files.py --src "/path/to/ready/PPSA99670" --require-complete
```

For a game-data overlay for an app already installed from the store, omit
`--require-complete`. An app-only folder is explicitly reported as needing game
data; a data-only overlay is explicitly reported as needing the separately
installed app. Missing files, changed bytes or invalid layout cause a nonzero
exit status. Additional files are reported as outside the checksum inventory,
so saves/mods added later are not silently described as verified.

To recheck a copy on USB, point `--src` at that copied title folder and keep the
manifest beside it, or pass `--manifest "/path/to/MANIFEST-PPSA99670.json"`.
Optional `--report "/path/to/new-report.json"` saves the results outside the
title folder. Reports list paths/check results, never file contents; review them
for personal filenames before sharing. Existing reports are not overwritten.

The manifest verifies **copy integrity since preparation**, plus expected file
layout and title metadata. It does not prove dump authenticity, supported game
content, generated-module compatibility, console registration or gameplay.
Ocarina/Majora archives also receive a ZIP CRC check; disc images receive header,
revision and file-table bounds checks, not a complete disc integrity test.
For folders made with older helpers or by hand, prepare a new folder from your
original app/game inputs with v1.1.0+ to obtain a manifest. Do not generate a new
baseline from files you suspect are already damaged.

Only after preparation finishes, optional FTP transfer is a separate command:

```sh
python3 transfer-files.py --src "/path/to/ready/PPSA99670" --console YOUR_PS5_IP --ftp-port 2121 --remote-dir "/YOUR/INSTALLED/PATH/PPSA99670" --closed
```

`transfer-files.py` does not compile, extract or prepare game files. You can skip
it entirely and copy the ready folder with any method you prefer.

`--remote-dir` is required and includes the title ID. There is no assumed M.2
path. Use `--ftp-user USERNAME` if the server requires a login (password is asked
privately). `--closed` confirms you saved and closed this game yourself. Existing
remote files are kept by default. `--replace-existing` replaces only selected
files and keeps `.before-install-*` backups. It never closes apps, deletes remote
folders or operates on another title.

FTP completion is checked against server-reported file sizes, not a full readback
hash. If a server exposes a decoded executable size and cannot provide its stored
size, app transfer stops with the original intact. Use local/USB copying or
another compatible FTP server. Game-data-only transfer avoids uploading the app.

## Change the game language

Needs app version 0.1.2 or newer. The default is English.

1. On the start screen, open the settings menu and choose **Gameplay**.
2. Set **Game language**, then start the game. If it was already running, close it
   and start it again.

The app's own menus stay in English. You can also set it by hand: with the game
closed, add or change the line `language = es` in `PPSA99670/user/larecomp.ini`,
using one of these values:

| Value | Language | Value | Language |
| --- | --- | --- | --- |
| `en-US` | English | `nl` | Dutch |
| `ja` | Japanese | `ru` | Russian |
| `fr` | French | `ko` | Korean |
| `de` | German | `zh-Hans` | Chinese (Simplified) |
| `it` | Italian | `zh-Hant` | Chinese (Traditional) |
| `es` | Spanish | | |

Any other value means English. In Japanese, Korean and Chinese, a few labels may
show empty boxes, because the app's replacement for the Switch system font does not
have those characters.

## Updates and recovering game files

Keep saves, configuration, mods and separately prepared game data. When copying
an app update manually, merge app files; do not delete the entire installed folder.
ProsperoStore updates can replace the app folder and move the old one (including
added game files) to `/data/prosperostore/previous/PPSA99670` or
`prosperostore/previous/PPSA99670` on that app's drive. If a game asks for data after
an update, restore **the game files above** from that previous folder or your
private backup into the new title folder. Preserve the current saves/settings;
do not replace the whole new app with the old folder. Recover those files before
another store update replaces the previous backup.

## If it does not start

- **Missing game data:** check the exact relative path and avoid an extra nested
  title folder. A store app contains no commercial game data.
- **Wrong revision/package:** use the supported revision and matching converter;
  renaming a compressed dump does not unpack it.
- **FTP cannot connect:** check the IP/port displayed by the console server and
  that both devices can reach each other. Wired LAN and PS5 Upload are not prerequisites.
- **No home-screen tile:** confirm your loader scans the destination and that
  the whole `sce_sys/` folder was copied, then refresh/register with that loader.
- **Helper says it kept existing files:** it did not replace those files. Check
  your selection/version before deliberately using `--replace-existing`.
- **Game data vanished after a store update:** see recovery above.

When reporting a problem, give the game/app version, loader, storage location,
transfer method, exact failing step and error text. Do not send dumps, keys or saves.

The file helper has local-copy and ordinary-FTP integration tests on Linux.
Native Windows/macOS execution and internal/USB console gameplay have not been
verified for this update. Existing gameplay testing used the developer's firmware
9.00 setup; this guide does not claim every firmware/loader combination works.

Implementation references: [store locations/update behavior](https://github.com/darkxex/ProsperoStore#features),
[manual title-folder setup in Rush 2](https://github.com/Marice/rush2-ps5#installing),
and [USB/file-manager copying](https://github.com/SvenGDK/Prospero-Explorer#what-it-does).
The helper is original MIT-licensed Python code; it does not embed these projects.
