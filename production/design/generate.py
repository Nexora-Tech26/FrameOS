#!/usr/bin/env python3
"""Generate GNOME Shell palette assets from canonical design tokens."""
import json,sys,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=json.loads((root/'design/tokens.json').read_text())
assert set(p)=={'light','dark','oled'}
for v in p.values():
    assert set(v)=={'window','surface','secondary','elevated','accent','accent_surface','foreground','muted','border','destructive','success','accent_foreground','tertiary','warning'}
    assert all(re.fullmatch(r'#[0-9A-Fa-f]{6}',c) for c in v.values())
dest=Path(sys.argv[1])
dest.mkdir(parents=True,exist_ok=True)
(dest/'design-tokens.js').write_text('export const PALETTES = '+json.dumps(p,sort_keys=True)+';\n')
lines=['/* Generated FrameUI palette; geometry is unchanged. */']
for mode,v in p.items():
    # Match the existing per-actor light/high contrast conventions.
    selector='.frame-light' if mode=='light' else '.frame-oled' if mode=='oled' else ':not(.frame-light):not(.frame-oled):not(.frame-contrast)'
    roots=[x+selector for x in ('.frame-taskbar','.frame-bubble','.frame-start-menu','.frame-control-panel','.frame-notification-panel','.frame-window-tools')]
    if mode=='dark':
        # St CSS has limited selector support: use explicit class assigned by extension.
        roots=[x+'.frame-dark' for x in ('.frame-taskbar','.frame-bubble','.frame-start-menu','.frame-control-panel','.frame-notification-panel','.frame-window-tools')]
    lines.append(','.join(roots)+' {color:'+v['foreground']+';}')
    for child in ('.frame-section','.frame-workspace-button','.frame-control-link','.frame-search','.frame-control-tile:checked','.frame-action:checked','.frame-start-button:checked'):
        decl=('color:'+v['muted']+';' if child in ('.frame-section','.frame-workspace-button') else 'background-color:'+v['accent_surface']+';color:'+v['foreground']+';' if ':checked' in child else 'background-color:'+v['secondary']+';color:'+v['foreground']+';')
        lines.append(','.join(r+' '+child for r in roots)+' {'+decl+'}')
(dest/'design-palette.css').write_text('\n'.join(lines)+'\n')
