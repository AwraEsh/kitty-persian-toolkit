#!/usr/bin/env bash
set -euo pipefail

repo=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
export XDG_CONFIG_HOME="$scratch/config" XDG_DATA_HOME="$scratch/data"
export XDG_STATE_HOME="$scratch/state" ZDOTDIR="$scratch/zsh"
export KITTY_FA_BIN_DIR="$scratch/bin"
mkdir -p "$XDG_CONFIG_HOME/kitty" "$ZDOTDIR" "$scratch/mock-bin"

# Simulate installed programs so the configuration tests run without a GUI or fonts.
cat > "$scratch/mock-bin/kitty" <<'MOCK'
#!/bin/sh
printf 'kitty %s created by Kovid Goyal\n' "${KITTY_FA_TEST_VERSION:-0.41.1}"
MOCK
cat > "$scratch/mock-bin/fc-match" <<'MOCK'
#!/bin/sh
case "$3" in
  'JetBrainsMono Nerd Font:'*|'JetBrains Mono:'*|'Vazirmatn:'*) printf '%s\n/mock/font.ttf' "${3%%:*}" ;;
  *) printf 'Fallback Sans\n/mock/fallback.ttf' ;;
esac
MOCK
printf '#!/bin/sh\nexit 0\n' > "$scratch/mock-bin/zsh"
printf '#!/bin/sh\nexit 0\n' > "$scratch/mock-bin/fc-cache"
chmod +x "$scratch/mock-bin/"*
export PATH="$scratch/mock-bin:$PATH"

printf 'font_family monospace\n' > "$XDG_CONFIG_HOME/kitty/kitty.conf"
printf 'export EXAMPLE=1\n' > "$ZDOTDIR/.zshrc"
"$repo/kitty-fa" setup --method mapped --theme midnight
"$repo/kitty-fa" appearance aurora
"$repo/kitty-fa" appearance ember
cp "$ZDOTDIR/.zshrc" "$scratch/expected-zshrc"
"$repo/kitty-fa" persian --method mapped
python3 - "$ZDOTDIR/.zshrc" "$scratch/expected-zshrc" <<'PYTEST'
from pathlib import Path
import sys
assert Path(sys.argv[1]).read_bytes() == Path(sys.argv[2]).read_bytes()
PYTEST
test "$(grep -c '^include kitty-fa/persian.conf$' "$XDG_CONFIG_HOME/kitty/kitty.conf")" = 1
test "$(grep -c '^include kitty-fa/appearance.conf$' "$XDG_CONFIG_HOME/kitty/kitty.conf")" = 1
grep -q '^font_family monospace$' "$XDG_CONFIG_HOME/kitty/kitty.conf"
grep -q '^export EXAMPLE=1$' "$ZDOTDIR/.zshrc"
grep -q '^setopt MULTIBYTE$' "$ZDOTDIR/.zshrc"
test -x "$KITTY_FA_BIN_DIR/fa-view"
if "$repo/kitty-fa" persian --method mapped --base-family 'Nonexistent Font' > "$scratch/error" 2>&1; then
    echo 'Expected missing-font error' >&2
    exit 1
fi
grep -q 'Missing font families' "$scratch/error"
KITTY_FA_TEST_VERSION=0.25.0 "$repo/kitty-fa" appearance aurora
! grep -q '^cursor_trail' "$XDG_CONFIG_HOME/kitty/kitty-fa/appearance.conf"
! grep -q '^cursor_blink_interval.*ease-in-out' "$XDG_CONFIG_HOME/kitty/kitty-fa/appearance.conf"
"$repo/kitty-fa" remove all
! grep -q '^include kitty-fa/' "$XDG_CONFIG_HOME/kitty/kitty.conf"
! grep -q '^setopt MULTIBYTE$' "$ZDOTDIR/.zshrc"
grep -q '^export EXAMPLE=1$' "$ZDOTDIR/.zshrc"
grep -q '^font_family monospace$' "$XDG_CONFIG_HOME/kitty/kitty.conf"
echo "Smoke test passed."

# Wizard integration tests use the same isolated config and mocked programs.
cp "$XDG_CONFIG_HOME/kitty/kitty.conf" "$scratch/wizard-before"
printf '3\n2\n2\n' | "$repo/kitty-fa" wizard --dry-run > "$scratch/plan"
grep -q 'appearance aurora --effects reduced' "$scratch/plan"
python3 - "$XDG_CONFIG_HOME/kitty/kitty.conf" "$scratch/wizard-before" <<'PYTEST'
from pathlib import Path
import sys
assert Path(sys.argv[1]).read_bytes() == Path(sys.argv[2]).read_bytes()
PYTEST
printf '3\n3\n3\ny\n' | "$repo/kitty-fa" wizard > "$scratch/applied"
grep -q 'Setup finished' "$scratch/applied"
grep -q '^cursor_trail 0$' "$XDG_CONFIG_HOME/kitty/kitty-fa/appearance.conf"
grep -q '^cursor_blink_interval 0$' "$XDG_CONFIG_HOME/kitty/kitty-fa/appearance.conf"
printf '3\n1\n1\nn\n' | "$repo/kitty-fa" wizard > "$scratch/cancelled"
grep -q 'Cancelled' "$scratch/cancelled"
grep -q '^cursor_blink_interval 0$' "$XDG_CONFIG_HOME/kitty/kitty-fa/appearance.conf"
printf '6\n2\ny\n' | "$repo/kitty-fa" wizard > "$scratch/removed"
! grep -q '^include kitty-fa/appearance.conf$' "$XDG_CONFIG_HOME/kitty/kitty.conf"
if printf '2\n2\nNonexistent Font\n' | "$repo/kitty-fa" wizard > "$scratch/blocked" 2>&1; then
    echo 'Expected wizard missing-font error' >&2
    exit 1
fi
grep -q 'Wizard blocked' "$scratch/blocked"
! grep -q '^include kitty-fa/persian.conf$' "$XDG_CONFIG_HOME/kitty/kitty.conf"
python3 "$repo/scripts/test-wizard.py"
echo "Wizard checks passed."
