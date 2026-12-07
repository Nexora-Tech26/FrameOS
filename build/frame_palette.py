"""Semantic FrameUI palette, independent of GTK for validation."""
import json
from pathlib import Path
def load_tokens():
    path=Path('/usr/share/frameos/design/tokens.json')
    if not path.is_file():
        path=Path(__file__).resolve().parents[1]/'production/design/tokens.json'
    return json.loads(path.read_text(encoding='utf-8'))
def gtk_colors(mode):
    p=load_tokens()[mode]
    mapping={'window_bg_color':'window','window_fg_color':'foreground','view_bg_color':'surface','view_fg_color':'foreground','card_bg_color':'elevated','card_fg_color':'foreground','sidebar_bg_color':'secondary','sidebar_fg_color':'foreground','accent_bg_color':'accent','accent_color':'accent','destructive_color':'destructive','success_color':'success','frame_selection':'accent_surface','frame_border':'border','frame_muted':'muted'}
    out={k:p[v] for k,v in mapping.items()}
    # Mode-specific foreground keeps filled buttons legible.
    out['accent_fg_color']=p['accent_foreground']
    return out
