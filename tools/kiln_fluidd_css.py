#!/usr/bin/env python3
# Writes kiln-fluidd/custom.css: the Fluidd theme for Kiln OS. Kiln's
# Fluidd is part of the OS image, so the FLSUN preset in Fluidd's
# config.json (fluidd_preset.py, DeltaKit only) can't be used there.
# Instead custom.css paints theme/sidebar-logo.png over Fluidd's own logo
# in the top bar and in the page's bottom right corner. Fluidd reads only
# custom.css and background.* from .fluidd-theme, so the logo goes in as a
# data URI. Run it again after changing theme/sidebar-logo.png:
#
#   python3 tools/kiln_fluidd_css.py
import base64
import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(ROOT, "theme", "sidebar-logo.png")
OUT = os.path.join(ROOT, "kiln-fluidd", "custom.css")

CSS = """\
/* FLSUN theme for Fluidd on Kiln OS, from deltakit-theme. Made by
   tools/kiln_fluidd_css.py from theme/sidebar-logo.png; edit that and run
   it again. The Klipper module copies this file into config/.fluidd-theme. */

/* Top bar: the logo in place of Fluidd's. Fluidd 1.38 calls the logo's
   box .app-icon, older versions .logo-wrapper. */
.toolbar-logo {{
  width: auto !important;
  padding: 0 4px;
}}
.logo-wrapper svg,
.app-icon svg {{
  display: none !important;
}}
.logo-wrapper,
.app-icon {{
  width: {width}px;
  height: 48px;
  background: url("data:image/png;base64,{data}") center / contain no-repeat;
}}

/* Bottom right: the same logo, faint (Fluidd keeps its own opacity), a
   little in from the corner. Shows while "Show background logo" is on in
   Fluidd's theme settings. */
.background-logo > * {{
  display: none !important;
}}
.background-logo {{
  width: 40vw !important;
  height: calc(40vw * {h} / {w}) !important;
  right: 1vw !important;
  bottom: 2vw !important;
  background: url("data:image/png;base64,{data}") center / contain no-repeat;
}}
"""

def main():
    with open(LOGO, "rb") as f:
        png = f.read()
    w, h = struct.unpack(">II", png[16:24])
    # Fills the 48px top bar at the logo's aspect.
    width = round(48 * w / h)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="\n") as f:
        f.write(CSS.format(width=width, w=w, h=h,
                           data=base64.b64encode(png).decode()))
    print("wrote %s (top-bar logo %dx48)" % (OUT, width))

if __name__ == "__main__":
    main()
