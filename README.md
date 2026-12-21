# Kitty Persian Toolkit

[![Linux smoke checks](https://github.com/AwraEsh/kitty-persian-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/AwraEsh/kitty-persian-toolkit/actions/workflows/ci.yml)

[راهنمای کامل فارسی](README.fa.md)

Independent tools for Persian-friendly Kitty and Zsh configuration, local font composition, and terminal appearance.

The toolkit keeps the Latin and ASCII numeral glyph advances of JetBrains Mono Nerd Font, adds the Arabic-script glyphs and shaping tables of Vazirmatn, and provides three interchangeable appearance profiles.

**Important:** Kitty has limited right-to-left shaping and does not implement full Unicode bidirectional layout. Font changes cannot make mixed-direction Zsh editing behave like a graphical text editor. The included `fa-view` command uses Pango to show correctly shaped, reordered, read-only UTF-8 text inside Kitty. It displays an image.

## Appearance profiles

| Midnight (recommended) | Aurora | Ember |
| --- | --- | --- |
| ![Midnight](screenshots/midnight.png) | ![Aurora](screenshots/aurora.png) | ![Ember](screenshots/ember.png) |
| Deep blue, smooth teal trail | Violet with a longer trail | Warm charcoal, quick amber trail |

### Midnight with Persian and English

![Kitty with Midnight and Pango-rendered Persian and English](screenshots/combined.png)

Screenshots show actual Kitty windows on Linux. For still images, cursor blinking was paused so the cursor is visible. The combined screenshot uses `fa-view` for the Persian block. The ordinary command prompt retains Kitty's native text renderer.

## Requirements

- Linux, Python 3.9+, Kitty, Zsh, Fontconfig. The setup honors XDG config/data/state paths, `KITTY_CONFIG_DIRECTORY` and an exported `ZDOTDIR`.
- Install JetBrains Mono Nerd Font (four TTF styles for the hybrid method) and Vazirmatn. The hybrid method needs the variable `Vazirmatn[wght].ttf` source. The mapped method uses installed fonts and does not need fontTools.
- Optional: Pango CLI (`pango-view`) for accurate read-only Persian rendering.
- Kitty 0.41 or later for the full cursor animation settings. Older versions get a simpler cursor configuration.
- No root access is needed for the user-level setup.

Package names vary by distribution. Example commands:

| Linux | Core dependencies |
| --- | --- |
| Debian / Ubuntu | `sudo apt install kitty zsh fontconfig python3 python3-fonttools pango1.0-tools` |
| Fedora | `sudo dnf install kitty zsh fontconfig python3 python3-fonttools pango` |
| Arch Linux | `sudo pacman -S kitty zsh fontconfig python python-fonttools pango` |

If your distribution does not package the desired font, download its source files from [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts/releases) and [Vazirmatn](https://github.com/rastikerdar/vazirmatn/releases).

## Setup

```sh
git clone https://github.com/AwraEsh/kitty-persian-toolkit.git
cd kitty-persian-toolkit
./kitty-fa doctor
```

### Interactive wizard

```sh
./kitty-fa wizard --dry-run
./kitty-fa wizard
```

![Interactive setup wizard](screenshots/wizard.png)

The wizard uses an adaptive color interface. Use `--color always` to explicitly enable colors, or `--color never` for plain output. The wizard detects the Linux distribution and available dependencies, offers an explicitly selected package-manager command where supported, lets you choose font mapping or a local hybrid build, selects a theme and cursor-motion level, and presents the configuration plan before execution. Use q to cancel. The dry run performs no installation or configuration writes. The [full Persian guide](README.fa.md) explains every option.

For a non-interactive one-command setup, after installing the fonts:

```sh
./kitty-fa setup --theme midnight --set-default
```

This applies Persian settings and Midnight, then sets the user-level terminal preference. Run either feature separately if desired. The default method reuses an existing hybrid font when available; otherwise it maps installed fonts.

Choose one Persian method if you want to control the font setup explicitly.

**A. Quick mapped fonts.** Map the Arabic Unicode ranges to installed Vazirmatn, with the selected Latin font as the primary face.

```sh
./kitty-fa persian --method mapped --base-family 'JetBrainsMono Nerd Font'
```

Use `--base-family 'JetBrains Mono'` for the unpatched JetBrains font. Pass `--font-size 13` if you prefer larger cells.

**B. Build a custom hybrid font.** Use four JetBrains Mono Nerd TTFs named `JetBrainsMonoNerdFont-Regular.ttf`, `-Bold.ttf`, `-Italic.ttf` and `-BoldItalic.ttf`, plus the variable Vazirmatn font. Replace the paths with your own.

```sh
./kitty-fa persian --method hybrid \
  --base-dir "$HOME/.local/share/fonts/JetBrainsMonoNerd" \
  --vazir "/usr/share/fonts/truetype/vazirmatn/Vazirmatn[wght].ttf"
```

For another compatible JetBrains file prefix, use `--base-prefix JetBrainsMono` or `--base-prefix JetBrainsMonoNerdFontMono`. The builder verifies the Arabic character mappings and existing non-Arabic glyph advances in all four styles.

If the source fonts are already indexed, `./kitty-fa persian --method hybrid` also attempts source detection. Explicit paths are preferred when several versions of a font are installed.

The script installs only user-local fonts, a targeted Fontconfig rule, a Kitty configuration include, a Zsh multibyte/UTF-8 block and the `fa-view` command.

### Appearance is independent

```sh
./kitty-fa appearance midnight
./kitty-fa appearance aurora
./kitty-fa appearance ember
```

Use `--effects reduced` for a simple blink without a trail, or `--effects off` for a steady cursor. The same option is available in `setup` and the wizard.

Each command replaces the managed appearance include. You can apply an appearance by itself or alongside the Persian settings. Kitty 0.41+ gets a smoothly blinking beam, a short animated cursor trail, a visual bell, a coordinated 16-color palette, tab styling and padding.

Reload Kitty with **Ctrl+Shift+F5**, or open another Kitty window. Open a new Zsh shell to pick up the Unicode settings.

### Make Kitty the default terminal

```sh
./kitty-fa default
```

This prefers Kitty in user-level XDG terminal lists and GNOME's default-terminal preference when available. On Debian-family machines, an additional privileged step changes the system-wide alternative.

```sh
./kitty-fa default --system
```

Other desktops may use their own default-terminal chooser. Select Kitty there if the desktop does not honor these settings.

### Correctly display mixed-direction text

Use this for Persian documents, notes, or output when the native Kitty grid separates letters or orders words incorrectly.

```sh
printf '%s\n' 'سلام دنیا، امروز برای برنامه‌نویسی آماده‌ایم.' 'Hello — سلام دنیا — 123' | fa-view
fa-view notes.txt
fa-view notes.txt --png notes.png
```

Use `--font`, `--width`, `--foreground`, and `--background` to customize this viewer. The command uses Pango's Unicode text layout and Kitty's graphics protocol. It does not change the stored text or shell input. For export, `--png` works without a Kitty window. Add `$HOME/.local/bin` to PATH if needed.

## Backups and removal

Your existing Kitty and Zsh configurations are preserved. Managed blocks reference configuration snippets under `kitty/kitty-fa/`. Before existing files are changed, copies are saved under `$XDG_STATE_HOME/kitty-fa/backups/` (normally `~/.local/state/kitty-fa/backups/`).

```sh
./kitty-fa remove appearance
./kitty-fa remove persian
./kitty-fa remove all
```

Removal unlinks the requested settings from Kitty and Zsh. Installed font files and the optional viewer remain available. Reload or reopen Kitty afterward. To restore the exact earlier file, copy its corresponding saved backup. Default-terminal preferences can be changed through your desktop settings or `update-alternatives`.

## Diagnostics and troubleshooting

Run `./kitty-fa doctor` before reporting a setup issue. It reports dependency paths, Kitty version, locale, font matches, configuration parse errors on recent Kitty versions, and the Debian terminal alternative when available.

| Error or symptom | Action |
| --- | --- |
| Missing font families | Install both named font families, run `fc-cache -f`, and verify with `kitty-fa doctor`. You may choose your existing Latin face with `--base-family`. |
| Missing base font styles | Verify the four input files and pass the exact `--base-dir` and `--base-prefix`. |
| FontTools unavailable | Install the distribution package or use a Python environment containing fontTools. |
| No cursor trail | Use Kitty 0.41 or later; earlier versions receive reduced settings. |
| Unknown Kitty option | Run the doctor command and check your Kitty version. Remove the appearance include with `./kitty-fa remove appearance` if needed. |
| Locale is not UTF-8 | Enable a UTF-8 locale for your distribution. The Zsh snippet tries C.UTF-8 and en_US.UTF-8 when available. |
| `fa-view` command missing | Add `~/.local/bin` to PATH or call the script by its absolute path. |
| `pango-view` missing | Install the Pango CLI package; this viewer is optional. |
| `fa-view` requires Kitty | Open Kitty or export a PNG using `--png`. |
| System default still opens another terminal | Desktop settings and the privileged system alternative are independent. Use the system command below on Debian-family distros, or your desktop's default-app chooser. |
| Persian words reverse while typing | This is Kitty's bidirectional editing limitation. Use the viewer for plain text and a bidi-capable editor for long Persian writing. |

Configuration files are written atomically, and existing files are backed up. If an install fails, the error message identifies the missing program/font/file or failed command. No packages are installed automatically.

## Technical notes

- The toolkit preserves native Vazirmatn glyph outlines and OpenType layout. It does not force Arabic glyphs into artificial fixed advances. Kitty's cell renderer can still introduce gaps.
- English and Persian input use a UTF-8 locale. The toolkit only sets a fallback locale when the active charmap is not UTF-8.
- The [Kitty font configuration documentation](https://sw.kovidgoyal.net/kitty/conf/#fonts) describes its limitations for bidirectional scripts.
- [Design and verification notes](docs/design-and-limitations.md) document the experiments and test environment.
- Fonts are built on the user's machine. No third-party font binaries are included. JetBrains Mono and Vazirmatn are distributed under their respective SIL Open Font Licenses.

## Development

```sh
bash scripts/smoke-test.sh
python3 scripts/test-wizard.py
bash scripts/capture-screenshots.sh  # optional, X11 + ImageMagick
```

The smoke test uses isolated paths and simulated tool/font availability. Actual font shaping and window screenshots were verified separately on Debian. See the [verification notes](docs/design-and-limitations.md).

## نصب سریع فارسی

ابتدا فونت‌های JetBrains Mono و Vazirmatn را نصب کنید. برای تنظیم فارسی:

```sh
./kitty-fa doctor
./kitty-fa setup --theme midnight --set-default
```

بعد از تغییر تنظیمات، Kitty را دوباره باز کنید. برای ساخت فونت ترکیبی از روش دوم در راهنمای بالا استفاده کنید.

موتور Kitty از راست‌به‌چپ کامل در زمان تایپ پشتیبانی نمی‌کند. برای دیدن متن فارسی با اتصال حروف و ترتیب درست کلمات، از این دستور استفاده کنید:

```sh
printf '%s\n' 'سلام دنیا و Hello World' | fa-view
```

برای بازگردانی تنظیمات مدیریت‌شده:

```sh
./kitty-fa remove all
```
