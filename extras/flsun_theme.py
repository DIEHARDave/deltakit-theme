# deltakit-theme on Kiln OS: puts the FLSUN Mainsail theme (theme/) in the
# config folder's .theme and the Fluidd theme (kiln-fluidd/) in
# .fluidd-theme when Klipper starts (Kiln plugins have no install script).
# FLSUN_THEME shows the state, FLSUN_THEME_RESTORE puts the old themes back
# before DISABLE_PLUGIN. On DeltaKit (the stock T1 system) install.sh does
# this instead and this file isn't used.
#
# The files are copied, not linked: the plugin lives in /data/ad5x/plugins,
# outside the folders Moonraker serves. A marker file in each folder says
# the copy is ours; any other folder is moved to flsun_theme_backup first.
#
# Copyright (C) 2026  DIEHARDave
#
# This file may be distributed under the terms of the GNU GPLv3 license.
import logging
import os
import shutil
import time

PLUGIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = ".flsun_theme"
# Files other plugins put in .theme that the theme must keep: navi.json
# holds Mainsail's custom sidebar links (diehard-pushraker's "Push
# notifications").
KEEP = ("navi.json",)
# (folder in this plugin, folder in the config directory, UI)
KINDS = (("theme", ".theme", "Mainsail"),
         ("kiln-fluidd", ".fluidd-theme", "Fluidd"))

def same_file(a, b):
    try:
        if os.path.getsize(a) != os.path.getsize(b):
            return False
        with open(a, "rb") as fa, open(b, "rb") as fb:
            return fa.read() == fb.read()
    except OSError:
        return False

class ThemeDir:
    """One theme folder in the config directory and the plugin's source
    for it."""
    def __init__(self, source, target, backup, ui):
        self.source = source
        self.target = target
        self.backup = backup
        self.ui = ui

    def ours(self):
        return os.path.isfile(os.path.join(self.target, MARK))

    def install(self):
        msg = []
        kept = {}
        if os.path.lexists(self.target) and not self.ours():
            # Carry the KEEP files over into the new folder.
            for fn in KEEP:
                path = os.path.join(self.target, fn)
                if os.path.isfile(path):
                    with open(path, "rb") as f:
                        kept[fn] = f.read()
            os.makedirs(os.path.dirname(self.backup), exist_ok=True)
            if os.path.lexists(self.backup):
                # The older backup is the theme from before the first
                # install; keep it as the one to restore.
                dest = "%s.%s" % (self.backup, time.strftime("%Y%m%d_%H%M%S"))
            else:
                dest = self.backup
            shutil.move(self.target, dest)
            msg.append("existing %s theme moved to %s" % (self.ui, dest))
        os.makedirs(self.target, exist_ok=True)
        wanted = set(os.listdir(self.source))
        changed = 0
        for fn, data in kept.items():
            if fn not in wanted:
                with open(os.path.join(self.target, fn), "wb") as f:
                    f.write(data)
        for fn in sorted(wanted):
            src = os.path.join(self.source, fn)
            dst = os.path.join(self.target, fn)
            if os.path.isfile(src) and not same_file(src, dst):
                shutil.copyfile(src, dst)
                changed += 1
        for fn in os.listdir(self.target):
            if fn != MARK and fn not in wanted and fn not in KEEP:
                path = os.path.join(self.target, fn)
                if os.path.isdir(path) and not os.path.islink(path):
                    shutil.rmtree(path)
                else:
                    os.remove(path)
                changed += 1
        with open(os.path.join(self.target, MARK), "w") as f:
            f.write("flsun\n")
        msg.append("%s theme %s" % (self.ui, "updated" if changed
                                    else "up to date"))
        return msg

    def restore(self):
        if not self.ours():
            return None
        kept = {}
        for fn in KEEP:
            path = os.path.join(self.target, fn)
            if os.path.isfile(path):
                with open(path, "rb") as f:
                    kept[fn] = f.read()
        shutil.rmtree(self.target)
        if os.path.lexists(self.backup):
            shutil.move(self.backup, self.target)
            done = "restored the previous %s theme" % (self.ui,)
        elif kept:
            os.makedirs(self.target)
            done = "removed the %s theme (there was none before)" % (self.ui,)
        else:
            return "removed the %s theme (there was none before)" % (self.ui,)
        # The KEEP files are the live ones (Moonraker may have rewritten
        # navi.json since the backup was made).
        for fn, data in kept.items():
            with open(os.path.join(self.target, fn), "wb") as f:
                f.write(data)
        return done

class FlsunTheme:
    def __init__(self, config):
        self.printer = config.get_printer()
        cfg = self.printer.get_start_args()["config_file"]
        cfgdir = os.path.dirname(os.path.abspath(cfg))
        self.backup_dir = os.path.join(cfgdir, "flsun_theme_backup")
        self.dirs = [ThemeDir(os.path.join(PLUGIN_DIR, src),
                              os.path.join(cfgdir, target),
                              os.path.join(self.backup_dir, target), ui)
                     for src, target, ui in KINDS]
        msg = []
        for d in self.dirs:
            try:
                msg += d.install()
            except OSError as e:
                logging.exception("flsun_theme: %s install failed", d.ui)
                msg.append("%s install failed: %s" % (d.ui, e))
        self.state = "; ".join(msg)
        logging.info("flsun_theme: %s", self.state)
        gcode = self.printer.lookup_object("gcode")
        gcode.register_command("FLSUN_THEME", self.cmd_FLSUN_THEME,
                               desc="Show the FLSUN theme state")
        gcode.register_command(
            "FLSUN_THEME_RESTORE", self.cmd_FLSUN_THEME_RESTORE,
            desc="Put back the themes from before the FLSUN theme"
                 " (run before DISABLE_PLUGIN NAME=flsun_theme)")

    def cmd_FLSUN_THEME(self, gcmd):
        lines = ["FLSUN theme: %s" % (self.state,)]
        for d in self.dirs:
            lines.append("%s: %s" % (d.ui, "installed" if d.ours()
                                     else "not installed"))
            if os.path.lexists(d.backup):
                lines.append("%s backup to restore: %s" % (d.ui, d.backup))
        gcmd.respond_info("\n".join(lines))

    def cmd_FLSUN_THEME_RESTORE(self, gcmd):
        done = [m for m in (d.restore() for d in self.dirs) if m]
        if not done:
            raise gcmd.error("FLSUN theme: not installed; nothing changed")
        try:
            # Leaves the folder if it still holds a set-aside theme.
            os.rmdir(self.backup_dir)
        except OSError:
            pass
        self.state = "; ".join(done)
        gcmd.respond_info("FLSUN theme: %s. Now run DISABLE_PLUGIN"
                          " NAME=flsun_theme (or RESTART puts the themes"
                          " back), then reload the page (Ctrl+F5)."
                          % (self.state,))

def load_config(config):
    return FlsunTheme(config)
