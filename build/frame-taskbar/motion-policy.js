export const TIMINGS = Object.freeze({open:250,close:200,minimize:300,maximize:280,workspace:320,control:350,notifications:250,toggle:180,theme:400,launcher:300,menu:150,wallpaper:600});
export function motionDuration(kind, enabled, profile) {
    if (!enabled || profile === 'efficiency') return 0;
    const base = TIMINGS[kind] ?? TIMINGS.open;
    return profile === 'balanced' ? Math.round(base * 0.75) : base;
}
