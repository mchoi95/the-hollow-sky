// Two honest tiers. The phone tier is tuned for an iPhone 14; the desk tier spends more everywhere.
export function detect() {
  const p = new URLSearchParams(location.search); const touch = matchMedia('(pointer: coarse)').matches || navigator.maxTouchPoints > 1; const t = p.get('q') || (touch ? 'phone' : 'desk');
  const base = {
    phone: { tier: 'phone', dpr: 2, scale: 0.72, minScale: 0.5, shadow: 1024, cloudRes: 0.28, cloudSteps: 24, reflRes: 0.34, patch: 16, lodRange: 95, waterRings: 48, layer: 512, cheapShadow: true, bloom: 4, treeNear: 48, treeMid: 165, treeShadow: 85, grass: 9000, grassR: 42, npc: 9, parts: 2200, msaa: 0, tex: 0.5 },
    desk: { tier: 'desk', dpr: 2, scale: 1.0, minScale: 0.55, shadow: 2048, cloudRes: 0.36, cloudSteps: 40, reflRes: 0.5, patch: 16, lodRange: 150, waterRings: 72, layer: 1024, cheapShadow: false, bloom: 5, treeNear: 95, treeMid: 330, treeShadow: 170, grass: 30000, grassR: 64, npc: 18, parts: 5000, msaa: 0, tex: 1 },
    test: { tier: 'test', dpr: 1, scale: 1.0, minScale: 1, shadow: 1024, cloudRes: 0.33, cloudSteps: 20, reflRes: 0.4, patch: 16, lodRange: 95, waterRings: 48, layer: 512, cheapShadow: true, bloom: 4, treeNear: 48, treeMid: 165, treeShadow: 85, grass: 9000, grassR: 42, npc: 9, parts: 2200, msaa: 0, tex: 0.5 },
  }[t]; base.touch = touch; return base;
}
