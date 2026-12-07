import {PALETTES} from './design-tokens.js';

// Pure color calculation: no shell actors or settings writes.
export function resolvePalette(mode, enabled, accent) {
    const base = PALETTES[mode] ?? PALETTES.dark;
    if (!enabled || !/^#[0-9a-f]{6}$/i.test(accent))
        return base;
    const rgb = accent.slice(1).match(/../g).map(x => parseInt(x, 16));
    const mix = (hex, weight) => {
        const original = hex.slice(1).match(/../g).map(x => parseInt(x, 16));
        return '#' + original.map((v, i) => Math.round(v * (1-weight) + rgb[i]*weight).toString(16).padStart(2,'0')).join('');
    };
    return {...base, surface: mix(base.surface, mode === 'oled' ? 0.035 : 0.10),
        secondary: mix(base.secondary, 0.12), elevated: mix(base.elevated, 0.14)};
}
