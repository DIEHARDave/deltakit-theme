<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo/deltakit-theme-logo-dark.png">
    <img src="docs/logo/deltakit-theme-logo.png" alt="DeltaKit Theme logo: a delta printer with a theme badge" width="520">
  </picture>
</p>

# DeltaKit Theme (deltakit-theme)

*Formerly FLSUN_theme. Part of DeltaKit, the plugin family for the FLSun T1 and T1 Pro. Folder, plugin and macro names on the printer are unchanged.*

> **Easiest install: use [DeltaKit Updater](https://github.com/DIEHARDave/deltakit-updater).** Install DeltaKit Updater once, then turn on `flsun_theme` in its **PLUGINS** window (a button in Mainsail's and Fluidd's Macros panel). It installs this plugin, keeps it updated and can remove it again. The manual steps under [Install](#install) still work.

> **Parts:** the printers, boards, readers and other gear that go with this project are listed at [projects.die-hard.net/gear](https://projects.die-hard.net/gear) (Amazon affiliate links).

The FLSun theme for Mainsail and Fluidd on the **FLSun T1 Pro**, installed as a plugin and kept up to date through Mainsail's and Fluidd's update manager.

| File | What it is |
| :--- | :--- |
| `theme/sidebar-logo.png` | Logo at the top of the sidebar |
| `theme/sidebar-background.png` | Sidebar background |
| `theme/main-background.png` | Page background |

Mainsail loads these from the hidden `.theme` folder in the config files and uses them straight away.

Fluidd gets a theme called **FLSUN** that uses the same logo: pick it in Fluidd's **Settings > Theme**. It shows the FLSun logo in the top left corner and, faintly, in the bottom right corner of the page (like Fluidd's other themes; turn that off with **Show logo in background**), on Fluidd's plain background. The files are in `fluidd/`:

| File | What it is |
| :--- | :--- |
| `fluidd/logo_flsun.svg` | The logo for the FLSUN preset; it shows `theme/sidebar-logo.png` |
| `fluidd/custom.css` | Fits the wide logo into Fluidd's background logo spot |

Fluidd lists its theme presets from `config.json` in its own folder (`~/fluidd`), and every Fluidd update replaces that file. With [DeltaKit Updater](https://github.com/DIEHARDave/deltakit-updater) managing Fluidd, the FLSUN preset is added back after each update. Otherwise, run `~/FLSUN_theme/fluidd_preset.py add` after updating Fluidd.

## Install

If you use [DeltaKit Updater](https://github.com/DIEHARDave/deltakit-updater), set `flsun_theme: yes` in `deltakit_plugins.cfg`, or run `ENABLE_PLUGIN NAME=flsun_theme` in the console.

To install by hand, SSH into the printer as `pi` (the default password is `1`).

1. Prepare the system. FLSun's system image can't reach GitHub as shipped: the clock starts about a year and a half in the past, the certificate links are missing, and git's https support was removed. These commands fix all three (skip them if another FLSUN_ plugin is already installed, since each of them makes the same fixes):

   ```sh
   sudo ntpdate -u -b time.google.com
   curl -fsSL --cacert /etc/ssl/certs/ca-certificates.crt https://raw.githubusercontent.com/DIEHARDave/deltakit-theme/main/prepare.sh | bash
   ```

   Don't use `timedatectl set-ntp true`: on this image it stops the time service rather than starting it.

2. Download and install the plugin:

   ```sh
   cd ~
   git clone https://github.com/DIEHARDave/deltakit-theme.git FLSUN_theme
   ~/FLSUN_theme/install.sh
   ```

The installer restarts Moonraker (not Klipper, so it's safe during a print). Reload Mainsail or Fluidd in your browser with Ctrl+F5 to see the theme. It is safe to run again, for example after a FLSun firmware update that resets your config.

## Your existing theme

The installer never deletes a theme. If `.theme` or `.fluidd-theme` already exists, it is moved to `~/printer_data/flsun_theme_backup/` before the plugin's theme goes in, and the uninstaller (or `DISABLE_PLUGIN NAME=flsun_theme`) moves it back. The uninstaller also removes the FLSUN preset from Fluidd and, if it was selected, switches Fluidd back to its default theme.

If you install again later and find a theme folder that isn't the plugin's (for example after a firmware update), the first backup stays the one that gets restored, and the newer folder is set aside next to it with the date added to its name.

## Files

| Path | What it is |
| :--- | :--- |
| `~/printer_data/config/.theme/` | Link to the Mainsail theme files in this repo (`theme/`). |
| `~/printer_data/config/.fluidd-theme/` | Link to the Fluidd theme files in this repo (`fluidd/`). |
| `~/fluidd/config.json` | Gets the FLSUN preset added to its `themePresets`. |
| `~/printer_data/config/flsun_theme.conf` | Link to the update manager entry; included from `moonraker.conf`. |
| `~/printer_data/flsun_theme_backup/` | Your previous theme folders, if you had any. |

Updates come through Mainsail's and Fluidd's update manager (`flsun_theme`). Don't edit the theme files through the link: an update would refuse to overwrite them. To use your own theme, uninstall the plugin instead.

## Uninstall

```sh
~/FLSUN_theme/uninstall.sh
rm -rf ~/FLSUN_theme
```

This puts your previous themes back, or leaves Mainsail's and Fluidd's default look if you didn't have one. The uninstaller keeps the clock-sync service from step 1.

## Kiln OS

On a T1 running [Kiln OS](https://github.com/djvalic/kiln-os), the same repo installs as a Kiln plugin named `flsun_theme`. Nothing from the DeltaKit steps above is needed there: no `install.sh`, no clock-sync service and no Moonraker restart.

### Install

Over SSH as root:

```sh
cd /data/ad5x/plugins
su klipper -s /bin/sh -c "git clone https://github.com/DIEHARDave/deltakit-theme.git flsun_theme"
```

Then run `ENABLE_PLUGIN NAME=flsun_theme` in the Mainsail or Fluidd console and reload the page (Ctrl+F5).

Kiln plugins have no install script, so the plugin's Klipper module (`extras/flsun_theme.py`) does the work each time Klipper starts. It copies `theme/` into the config folder's `.theme` and `kiln-fluidd/` into `.fluidd-theme`, and moves any theme that was there before to `config/flsun_theme_backup`. Mainsail's `navi.json` (custom sidebar links) is kept. After an update, run `RESTART` to pick up new theme files.

Kiln's Fluidd is part of the OS image, so there is no FLSUN preset in Fluidd's theme settings. Instead `kiln-fluidd/custom.css` shows the FLSun logo in Fluidd's top bar and, faintly, in the bottom right corner. It's made from `theme/sidebar-logo.png` by `python3 tools/kiln_fluidd_css.py`.

`FLSUN_THEME` shows the state.

### Uninstall

```text
FLSUN_THEME_RESTORE
DISABLE_PLUGIN NAME=flsun_theme
```

Run `FLSUN_THEME_RESTORE` first: it puts the previous themes back (a `RESTART` before `DISABLE_PLUGIN` would install the FLSUN theme again). Then remove `/data/ad5x/plugins/flsun_theme` if you want the files gone.

## License

Scripts are licensed under the GNU GPLv3. The theme images come from FLSun's T1 Pro firmware.
