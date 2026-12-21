#!/usr/bin/env bash
# Capture isolated Kitty preview windows on X11. Optional maintainer tool.
set -euo pipefail

repo=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
for command in kitty xwininfo xwd; do
    command -v "$command" >/dev/null || { echo "Missing command: $command" >&2; exit 1; }
done
if command -v magick >/dev/null; then
    converter=magick
elif command -v convert >/dev/null; then
    converter=convert
else
    echo 'ImageMagick is required for XWD conversion.' >&2
    exit 1
fi
if [[ -z "${DISPLAY:-}" ]]; then
    echo 'Run this helper from an X11 session or nested X server.' >&2
    exit 1
fi

scratch=$(mktemp -d)
pid=
cleanup() {
    if [[ -n "$pid" ]]; then kill "$pid" 2>/dev/null || true; fi
    rm -rf "$scratch"
}
trap cleanup EXIT
mkdir -p "$repo/screenshots"
if [[ "$#" -eq 0 ]]; then
    set -- midnight aurora ember combined wizard
fi
for mode in "$@"; do
    case "$mode" in
        midnight|aurora|ember|combined|wizard) ;;
        *) echo "Unknown preview: $mode" >&2; exit 1 ;;
    esac
    width=800
    height=380
    theme=$mode
    preview="$repo/scripts/preview.sh"
    if [[ "$mode" == combined ]]; then
        theme=midnight
        preview="$repo/scripts/preview-combined.sh"
    elif [[ "$mode" == wizard ]]; then
        theme=midnight
        preview="$repo/scripts/preview-wizard.sh"
        width=900
        height=580
    fi
    title="Kitty FA screenshot $mode $$"
    kitty --title "$title" --config "$repo/themes/$theme.conf" \
      -o remember_window_size=no -o initial_window_width="$width" -o initial_window_height="$height" \
      -o "font_family=${KITTY_FA_SCREEN_FONT:-JetVazir Terminal}" -o font_size=12 \
      -o background_opacity=1 -o cursor_blink_interval=0 \
      sh "$preview" > "$scratch/kitty.log" 2>&1 &
    pid=$!
    id=
    for _ in {1..40}; do
        id=$(xwininfo -root -tree | awk -v t="$title" 'index($0,t) && /\("kitty"/ {if(!found++) print $1}')
        [[ -n "$id" ]] && break
        sleep 0.25
    done
    if [[ -z "$id" ]]; then
        cat "$scratch/kitty.log" >&2
        echo "Kitty preview window unavailable: $mode" >&2
        exit 1
    fi
    sleep 2
    xwd -silent -id "$id" -out "$scratch/capture.xwd"
    "$converter" "$scratch/capture.xwd" "$repo/screenshots/$mode.png"
    kill "$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
    pid=
    echo "Captured $mode"
done
