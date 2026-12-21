"""Portable, dependency-free interactive setup for Kitty Persian Toolkit."""
import os
import importlib.util
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / 'kitty-fa'
FONT_FAMILY = 'JetBrainsMono Nerd Font'
COLOR_MODE = 'auto'
PALETTE = {
    'accent': '1;36', 'primary': '1;37', 'muted': '90', 'secondary': '35',
    'success': '1;32', 'warning': '1;33', 'error': '1;31',
    'banner': '1;30;46', 'selected': '1;30;46',
}
FACES = ('Regular', 'Bold', 'Italic', 'BoldItalic')
PACKAGE_MANAGERS = (
    (('debian', 'ubuntu', 'linuxmint', 'pop', 'raspbian'), 'apt', ('install',)),
    (('fedora', 'rhel', 'centos', 'rocky', 'almalinux', 'nobara'), 'dnf', ('install',)),
    (('arch', 'manjaro', 'endeavouros', 'garuda'), 'pacman', ('-S', '--needed')),
    (('suse', 'opensuse', 'opensuse-leap', 'opensuse-tumbleweed'), 'zypper', ('install',)),
    (('alpine',), 'apk', ('add',)),
    (('void',), 'xbps-install', ('-S',)),
)

class Cancelled(Exception):
    """The user cancelled selection before applying changes."""


class SetupBlocked(Exception):
    """A missing prerequisite prevented the selected setup."""


def parse_os_release(text):
    values = {}
    for line in text.splitlines():
        key, separator, value = line.partition('=')
        if separator and key in ('ID', 'ID_LIKE', 'PRETTY_NAME', 'NAME'):
            try:
                fields = shlex.split(value)
                values[key] = ' '.join(fields)
            except ValueError:
                continue
    return values


def system_release():
    for path in (Path('/etc/os-release'), Path('/usr/lib/os-release')):
        try:
            return parse_os_release(path.read_text(encoding='utf-8'))
        except (OSError, UnicodeError):
            continue
    return {}


def package_manager(release, available=shutil.which):
    ids = {release.get('ID', '').lower(), *release.get('ID_LIKE', '').lower().split()}
    for families, command, flags in PACKAGE_MANAGERS:
        if ids.intersection(families) and available(command):
            return command, flags
    # A niche distribution may use one of these package managers. Prefer an
    # identified system manager and avoid guessing on mixed-manager systems.
    if not ids - {''}:
        found = [(command, flags) for _, command, flags in PACKAGE_MANAGERS
                 if available(command)]
        if len(found) == 1:
            return found[0]
    return None


def package_command(missing, release, available=shutil.which):
    manager = package_manager(release, available)
    if not manager:
        return None
    command, flags = manager
    packages = list(dict.fromkeys('fontconfig' if item in ('fc-match', 'fc-cache') else item
                                  for item in missing))
    prefix = []
    if os.geteuid() != 0:
        if available('sudo'):
            prefix = ['sudo']
        elif available('doas'):
            prefix = ['doas']
        else:
            return None
    return prefix + [command, *flags, *packages]


def color(text, role):
    enabled = COLOR_MODE == 'always' or (
        COLOR_MODE == 'auto' and sys.stdout.isatty() and 'NO_COLOR' not in os.environ
        and os.environ.get('TERM') != 'dumb'
    )
    if enabled:
        return f'\033[{PALETTE.get(role, role)}m{text}\033[0m'
    return text


def symbol(text, fallback):
    try:
        text.encode(sys.stdout.encoding or 'utf-8')
        return text
    except (UnicodeError, LookupError):
        return fallback


def heading(text):
    print('\n' + color(symbol('━━  ', '--  '), 'accent') + color(text, 'primary'))


def status_line(label, value, role='primary'):
    print('  ' + color(f'{label:<13}', 'muted') + color(value, role))


def alert(message, role='warning'):
    print('  ' + color('!', role) + ' ' + message)


def ask(prompt, default=None):
    suffix = f' {color(f"[{default}]", "accent")}' if default is not None else ''
    answer = input(f'  {color(symbol("❯", ">"), "accent")} {prompt}{suffix}: ').strip()
    if answer.lower() == 'q':
        raise Cancelled
    return answer or default or ''


def choose(title, options, default='1'):
    heading(title)
    for key, label in options.items():
        marker = color(symbol('›', '>'), 'accent') if key == default else ' '
        badge = color(f' {key} ', 'selected') if key == default else color(f' {key} ', 'secondary')
        suffix = '  ' + color('default', 'muted') if key == default else ''
        print(f'  {marker} {badge}  {label}{suffix}')
    print('    ' + color(' q ', 'muted') + '  Cancel')
    while True:
        answer = ask('Choose', default)
        if answer in options:
            return answer
        alert('Enter one of the displayed choices, or q to cancel.')

def yes_no(prompt, default=False):
    while True:
        answer = ask(prompt + ' (y/n)', 'y' if default else 'n').lower()
        if answer in ('y', 'yes', 'n', 'no'):
            return answer in ('y', 'yes')
        alert('Enter y or n.')


def font_match(family):
    if not shutil.which('fc-match'):
        return '', ''
    result = subprocess.run(['fc-match', '-f', '%{family}\n%{file}', f'{family}:style=Regular'],
                            capture_output=True, text=True, timeout=10)
    if result.returncode:
        return '', ''
    names, _, file = result.stdout.partition('\n')
    return names, file


def installed(family):
    names, _ = font_match(family)
    return family.casefold() in [item.strip().casefold() for item in names.split(',')]


def hybrid_ready():
    data = Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local/share'))
    folder = data / 'fonts/JetVazirTerminal'
    return all((folder / f'JetVazirTerminal-{style}.ttf').is_file() for style in FACES)


def default_latin():
    for family in (FONT_FAMILY, 'JetBrains Mono'):
        if installed(family):
            return family
    names, _ = font_match('monospace')
    return names.split(',')[0].strip() or FONT_FAMILY


def font_size():
    while True:
        value = ask('Font size in points (6-48)', '12')
        try:
            if 6 <= float(value) <= 48:
                return value
        except ValueError:
            pass
        alert('Enter a number from 6 to 48.')


def path_prompt(label, default, kind):
    while True:
        value = Path(ask(label, default)).expanduser()
        if (value.is_dir() if kind == 'directory' else value.is_file()):
            return value
        alert(f'{label}: {value} is not an existing {kind}.')


def source_paths(family):
    _, base_file = font_match(family)
    _, vazir_file = font_match('Vazirmatn')
    base = Path(base_file) if base_file else None
    prefix = (base.name.removesuffix('-Regular.ttf')
              if base and base.name.endswith('-Regular.ttf') else 'JetBrainsMonoNerdFont')
    while True:
        directory = path_prompt('Directory with four Latin TTF faces',
                                str(base.parent) if base else None, 'directory')
        prefix = ask('Latin font filename prefix', prefix)
        missing = [style for style in FACES if not (directory / f'{prefix}-{style}.ttf').is_file()]
        if not missing:
            break
        alert('Missing TTF faces: ' + ', '.join(missing) + '. Check the directory and prefix.')
    vazir = path_prompt('Variable Vazirmatn TTF file', vazir_file or None, 'file')
    return ['--base-dir', str(directory), '--base-prefix', prefix, '--vazir', str(vazir)]


def persian_command(dry_run):
    heading('Persian input & font')
    print('Kitty has limited native right-to-left editing. fa-view provides correctly shaped read-only text.')
    options = {
        '1': 'Use existing hybrid font, or map installed fonts (recommended)',
        '2': 'Map installed Latin and Vazirmatn font families',
        '3': 'Build a hybrid from four Latin TTF faces and variable Vazirmatn',
    }
    method = choose('Font method', options)
    command = ['persian', '--method', {'1': 'auto', '2': 'mapped', '3': 'hybrid'}[method]]
    if method != '1' or not hybrid_ready():
        family = ask('Latin font family', default_latin())
        command += ['--base-family', family]
        if method == '3':
            if importlib.util.find_spec('fontTools') is None:
                print('FontTools is required for generation. Install your distribution’s python3-fonttools or python-fonttools package.')
                if not dry_run:
                    raise SetupBlocked('Install FontTools before building the hybrid font.')
            command += source_paths(family)
        else:
            missing = [name for name in (family, 'Vazirmatn') if not installed(name)]
            if missing:
                alert('Missing font families: ' + ', '.join(missing))
                print('Install the source fonts and refresh Fontconfig with fc-cache -f.')
                print('See README.fa.md for font download and installation steps.')
                if not dry_run:
                    raise SetupBlocked('Install the missing fonts and rerun the wizard.')
    command += ['--font-size', font_size()]
    return command


def appearance_command():
    theme = choose('Appearance', {'1': color(symbol('●', '*'), 'accent') + '  Midnight - deep blue / teal',
                                  '2': color(symbol('●', '*'), 'secondary') + '  Aurora - violet / lavender',
                                  '3': color(symbol('●', '*'), 'warning') + '  Ember - warm charcoal / amber'})
    effects = choose('Cursor effects', {'1': 'Theme defaults (animated cursor on supported Kitty)',
                                        '2': 'Reduced motion (ordinary blink, no trail)',
                                        '3': 'No cursor animation (steady cursor)'})
    return ['appearance', {'1': 'midnight', '2': 'aurora', '3': 'ember'}[theme],
            '--effects', {'1': 'theme', '2': 'reduced', '3': 'off'}[effects]]


def default_command(optional=False):
    options = {'1': 'User-level default (XDG / supported desktop settings)'}
    if shutil.which('update-alternatives'):
        options['2'] = 'User-level + system alternative (requires administrator access)'
    if optional:
        options['0'] = 'Keep existing default terminal'
    selected = choose('Default terminal', options, '0' if optional else '1')
    if selected == '0':
        return None
    return ['default'] + (['--system'] if selected == '2' else [])


def dependencies(required, release, dry_run):
    missing = [name for name in required if not shutil.which(name)]
    if not missing:
        return True
    heading('Missing dependencies')
    print(', '.join(missing))
    command = package_command(missing, release)
    if command:
        print('Suggested package command:', shlex.join(command))
        if not dry_run and yes_no('Run this package-manager command now?'):
            result = subprocess.run(command)
            if result.returncode == 0:
                remaining = [name for name in required if not shutil.which(name)]
                if not remaining:
                    return True
                print('Still unavailable:', ', '.join(remaining))
            else:
                print(f'Package manager exited with status {result.returncode}.')
    else:
        print('Install these programs using your distribution or environment package manager.')
        print('Consult README.fa.md for Linux package examples.')
    if dry_run:
        print('Dry run: dependencies would need to be installed before applying this plan.')
        return True
    print('No toolkit settings have been applied. Resolve the dependencies and run the wizard again.')
    return False


def execute(plan, dry_run):
    heading('Review your setup')
    for index, command in enumerate(plan, 1):
        print(f'  {color(f"{index:02d}", "accent")}  {color(shlex.join(["./kitty-fa", *command]), "secondary")}')
    print('Toolkit configuration changes use managed blocks and existing-file backups.')
    if dry_run:
        print('\n' + color('  ' + symbol('✓', '+') + ' Dry run complete. No configuration was written.', 'success'))
        return 0
    if plan != [['doctor']] and not yes_no('Apply these changes?'):
        raise Cancelled
    for index, command in enumerate(plan, 1):
        heading(f'[{index}/{len(plan)}] {command[0]}')
        result = subprocess.run([sys.executable, str(CLI), *command])
        if result.returncode:
            print(f'Step {index} failed (exit {result.returncode}). '
                  'Completed steps remain applied. See the error, run doctor, then retry or remove managed settings.')
            return result.returncode
    print('\n' + color('  ' + symbol('✓', '+') + ' Setup finished.', 'success'))
    print('Open a new Kitty window and Zsh shell to refresh settings. Run ./kitty-fa doctor to verify.')
    return 0


def run(dry_run=False, color_mode='auto'):
    global COLOR_MODE
    COLOR_MODE = color_mode
    release = system_release()
    print()
    print(color('  KITTY PERSIAN TOOLKIT  ', 'banner'))
    print(color('  Interactive setup', 'secondary') + '  ' + symbol('·', '|') + '  Persian / Zsh / Terminal')
    heading('System check')
    status_line('Distribution', release.get('PRETTY_NAME', release.get('NAME', 'Unknown Linux')))
    status_line('Desktop', os.environ.get('XDG_CURRENT_DESKTOP') or 'not detected')
    status_line('Python', '.'.join(map(str, sys.version_info[:3])))
    if shutil.which('kitty'):
        try:
            result = subprocess.run(['kitty', '--version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                status_line('Kitty', result.stdout.strip().removeprefix('kitty '), 'success')
            else:
                status_line('Kitty', 'installed (version check failed)', 'warning')
        except (OSError, subprocess.SubprocessError):
            status_line('Kitty', 'installed (version unavailable)', 'warning')
    else:
        status_line('Kitty', 'not installed', 'warning')
    pango = bool(shutil.which('pango-view'))
    status_line('Pango viewer', 'available' if pango else 'optional dependency missing',
                'success' if pango else 'warning')
    if dry_run:
        print('\n  ' + color(' PREVIEW ', 'selected') + '  No settings or packages will be changed.')
    try:
        mode = choose('What would you like to configure?', {
            '1': 'Full setup (Persian, appearance, optional default terminal)',
            '2': 'Persian font and Zsh settings only',
            '3': 'Appearance and cursor effects only',
            '4': 'Make Kitty the default terminal',
            '5': 'Run system and configuration diagnostics',
            '6': 'Remove managed settings',
        })
        if mode in ('1', '2'):
            required = ('kitty', 'zsh', 'fc-match', 'fc-cache')
        elif mode in ('3', '4'):
            required = ('kitty',)
        else:
            required = ()
        if not dependencies(required, release, dry_run):
            return 1
        plan = []
        if mode in ('1', '2'):
            plan.append(persian_command(dry_run))
        if mode in ('1', '3'):
            plan.append(appearance_command())
        if mode in ('1', '4'):
            command = default_command(optional=mode == '1')
            if command:
                plan.append(command)
        if mode == '5':
            plan.append(['doctor'])
        if mode == '6':
            choice = choose('Remove settings', {'1': 'Persian only', '2': 'Appearance only', '3': 'Both'})
            plan.append(['remove', {'1': 'persian', '2': 'appearance', '3': 'all'}[choice]])
        return execute(plan, dry_run)
    except SetupBlocked as error:
        print(f'Wizard blocked: {error}', file=sys.stderr)
        return 1
    except (Cancelled, EOFError):
        print('\n' + color('  Cancelled before applying the selected configuration.', 'warning'))
        return 0
    except KeyboardInterrupt:
        print('\nInterrupted. If an operation had started, use doctor to check completed steps.')
        return 130
    except (OSError, subprocess.SubprocessError) as error:
        print(f'Wizard could not complete: {error}', file=sys.stderr)
        return 1
