#!/bin/sh
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
printf '\033[1;36mJetVazir Terminal  /  Midnight\033[0m\n\n'
printf '  JetBrains Mono  0123456789  Aa Bb Cc  ->  !=  ===\n\n'
printf '\033[90m  Persian + English • Pango text rendering\033[0m\n'
printf '%s\n' 'سلام دنیا، امروز برای برنامه‌نویسی آماده‌ایم.' 'Hello World — سلام دنیا — version 1.4.8' 'پ چ ژ گ ک ی ش   ۰۱۲۳۴۵۶۷۸۹   می‌روم' | "$here/fa-view" --font 'JetVazir Terminal 20' --width 740
printf '\n  \033[1;32m❯\033[0m '
sleep 15
