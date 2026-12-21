# Design and verification notes

## Persian rendering

Kitty's fixed-cell GPU renderer performs limited Arabic shaping and does not implement full bidirectional editing. Persian and English share UTF-8 encoding, but correct text ordering and glyph layout require the renderer to apply the Unicode Bidirectional Algorithm and contextual font shaping.

Experiments on Debian 13 / GNOME / X11 with Kitty 0.41.1:

| Experiment | Observation |
| --- | --- |
| Local hybrid font with native Vazirmatn advances | Four faces selected by Kitty; Latin/Nerd mapping and Arabic characters displayed. Persian words sometimes had visible gaps and word order was reversed. |
| Kitty character-range mapping to Vazirmatn | Similar native text result. No improvement in sentence ordering. |
| FriBidi visual reorder with Kitty forced to LTR | Word order improved for prepared output. Cell spacing remained and this could not fix live shell editing. |
| Experimental fixed Arabic advances | Some joins improved, but narrow and wide glyphs were distorted. This approach was rejected for the shipped font. |
| DejaVu Sans Mono fallback | The Kitty cell and direction behavior remained. |
| GNOME Terminal / VTE 0.80.1 | Visually reordered mixed text better; proportional shapes still had cell spacing. |
| Pango with the hybrid font | Full joined Arabic shapes, correct word order and intact Latin text for plain-text document viewing. This became the optional `fa-view` path. |

The toolkit keeps native Kitty text behavior and puts its accurate read-only alternative in an explicit command. It does not rewrite program output, shell history, clipboard content, or typed commands.

## Verification

The local system was tested using the four generated hybrid faces and Kitty's actual font resolver. The generator verifies that all source-mapped Arabic codepoints survived and every non-Arabic source glyph kept its advance and side bearing. The exact visual result depends on the terminal's renderer, installed fonts and configuration.

Theme screenshots are captures of actual Kitty windows displaying sample output. The Persian/English combined image is an actual Kitty window that displays the optional Pango-rendered text via Kitty's graphics protocol. It is not a screenshot of fully bidirectional live editing.

Kitty configuration parsing, Zsh syntax checks, font resolution, and isolated installation/removal exercises should be re-run when modifying the scripts. The project's CI checks basic installation behavior without a graphical desktop. Only Debian 13 / Kitty 0.41.1 was visually tested; the distribution package examples are setup guidance.

## Source and licenses

- [Kitty configuration](https://sw.kovidgoyal.net/kitty/conf/)
- [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono)
- [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts)
- [Vazirmatn](https://github.com/rastikerdar/vazirmatn)
- [Pango](https://docs.gtk.org/Pango/)

The code is MIT-licensed. Source fonts follow their own licenses. The generated hybrid uses a separate family name and is built locally.
