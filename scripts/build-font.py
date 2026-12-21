#!/usr/bin/env python3
"""Build a user-local JetBrains Mono Nerd Font / Vazirmatn hybrid."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from fontTools import subset
from fontTools.merge import Merger
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.varLib.instancer import instantiateVariableFont

FAMILY = 'JetVazir Terminal'
RANGES = ((0x600, 0x6ff), (0x750, 0x77f), (0x870, 0x8ff),
          (0xfb50, 0xfdff), (0xfe70, 0xfeff))
STYLES = (('Regular', 400), ('Bold', 700), ('Italic', 400), ('BoldItalic', 700))

def build(base_path, vazir_path, output, style, weight, scratch):
    base = TTFont(base_path)
    vazir = TTFont(vazir_path)
    arabic_metadata = {identifier: vazir['name'].getDebugName(identifier) for identifier in (0,13,14)}
    if 'fvar' not in vazir:
        raise ValueError('Provide the variable Vazirmatn[wght].ttf source.')
    vazir = instantiateVariableFont(vazir, {'wght': weight}, inplace=True)
    if 'PfEd' in base:
        del base['PfEd']
    base_cmap = base.getBestCmap().copy()
    arabic = {cp for cp in vazir.getBestCmap() if any(lo <= cp <= hi for lo, hi in RANGES)}
    options = subset.Options()
    options.layout_features = ['*']
    options.hinting = False
    sub = subset.Subsetter(options)
    sub.populate(unicodes=arabic)
    sub.subset(vazir)
    scale_upem(vazir, base['head'].unitsPerEm)
    for table in base['cmap'].tables:
        if table.isUnicode():
            for cp in arabic:
                table.cmap.pop(cp, None)
    base_file, vazir_file = scratch/'base.ttf', scratch/'vazir.ttf'
    base.save(base_file)
    vazir.save(vazir_file)
    merged = Merger().merge([str(base_file), str(vazir_file)])
    for tag, fields in {
        'hhea': ('ascent', 'descent', 'lineGap'),
        'OS/2': ('sTypoAscender', 'sTypoDescender', 'sTypoLineGap', 'usWinAscent',
                 'usWinDescent', 'fsSelection'),
    }.items():
        for field in fields:
            setattr(merged[tag], field, getattr(base[tag], field))
    merged['post'].isFixedPitch = base['post'].isFixedPitch
    merged['OS/2'].usWeightClass = weight
    names = merged['name']
    for name_id in (1, 2, 3, 4, 6, 16, 17, 21, 22):
        names.removeNames(nameID=name_id)
    style_name = style.replace('BoldItalic', 'Bold Italic')
    for identifier, value in {
        1: FAMILY, 2: style_name, 3: FAMILY+' '+style, 4: FAMILY+' '+style_name,
        6: 'JetVazirTerminal-'+style, 16: FAMILY, 17: style_name,
    }.items():
        names.setName(value, identifier, 3, 1, 0x409)
        names.setName(value, identifier, 1, 0, 0)
    # Preserve the source copyright/license records and add attribution for the Arabic source.
    for identifier in (0, 13, 14):
        left = names.getDebugName(identifier)
        right = arabic_metadata[identifier]
        if right and right != left:
            value = '\n'.join(filter(None, (left, right)))
            names.setName(value, identifier, 3, 1, 0x409)
    out = output/f'JetVazirTerminal-{style}.ttf'
    merged.save(out)
    check = TTFont(out)
    cmap = check.getBestCmap()
    if not arabic <= cmap.keys():
        raise ValueError('Merged font is missing Arabic characters')
    if not all(check['hmtx'][cmap[cp]] == base['hmtx'][glyph]
               for cp, glyph in base_cmap.items() if cp not in arabic):
        raise ValueError('Base glyph advances changed')
    print(f'{out.name}: {len(arabic)} Arabic mappings, {len(cmap)} total')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-dir', type=Path, required=True)
    parser.add_argument('--base-prefix', default='JetBrainsMonoNerdFont')
    parser.add_argument('--vazir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='jetvazir-') as tmp:
        for style, weight in STYLES:
            build(args.base_dir/f'{args.base_prefix}-{style}.ttf', args.vazir,
                  args.output, style, weight, Path(tmp))

if __name__ == '__main__':
    main()
