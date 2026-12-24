# Technical contract (shared by everyone working on this)
- three.js, WebGL2, plain JS modules in `src/`, bundled with esbuild to `dist/` (static, relative URLs, GitHub Pages).
- Units: metres. +Y up. Characters and creatures face **+Z**. Origin at the feet / ground contact.
- Target: iPhone 14 class at 60 fps, Safari. Laptops get a richer tier. **WebP** textures only (no PNG/JPG in the build).
- Every downloaded thing goes in `CREDITS.md` with author, source URL and licence. CC0 or CC-BY only. No NC, no ND, no SA, no "free for personal use".
- Models: GLB, `EXT_meshopt_compression` + quantised via gltf-transform, WebP textures, no Draco.
- The game replaces materials with its own shader. It reads baseColor, normal, and ORM (R=AO, G=roughness, B=metal). Vertex colour R is baked ambient occlusion where present.
- Total first download target: under 25 MB before you are flying, everything else streams in after. Whole game under ~90 MB.
- `src/` is owned by the lead. Asset work writes only to `public/assets/<area>/`, `assets-src/<area>/` and its own `docs/<area>.md`.
