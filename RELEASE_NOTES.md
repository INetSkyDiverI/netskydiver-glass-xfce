# NetSkyDiver Glass XFCE v1.1.1

## What's new in v1.1.1

- Rendering icone parallelo con ThreadPoolExecutor: fino a 4× più veloce su CPU multi-core.
- Ridotto uso di CPU e memoria durante la generazione icone (LUT shadow precalcolata, BILINEAR per dimensioni ≤32px, cleanup esplicito immagini intermedie).
- Scrittura manifest in batch: un solo I/O su disco invece di uno per ogni applicazione.

---

# NetSkyDiver Glass XFCE v1.1.0

**Author / Autore: NetSkyDiver**

A smoked blue glass theme for XFCE, with animated panels and menus, original icon frames, space wallpapers, NetSkyDiver Mono and an optional two-panel desktop layout.

## What's new

- Glass icons for application menus and categories, generated locally from installed applications.
- Refresh icons after installing new applications with `netskydiver-glass-xfce refresh-icons`.
- Packages for Debian/Ubuntu/Mint, Arch Linux and Slackware, plus a portable user installer.
- Restore the previous XFCE appearance using `netskydiver-glass-xfce restore`.

Original theme code and packaging: MIT. Font: SIL OFL 1.1. Application icons and trademarks retain their respective rights and licenses. See CREDITS.md.

Tested on XFCE under Debian. Arch and Slackware packages were built but have not been tested on those distributions.
