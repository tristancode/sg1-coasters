// Previews of the coaster holder, rendered with three.js in headless Chromium.
//   previews/holder_with_coasters.png   the 4 coasters in the holder, from the front
//   previews/holder_empty.png           the holder alone, showing the fins, ramp and glyph row
//   previews/holder_black.png           the same in black filament
//   previews/holder_paint_*.png         paint schemes (see PAINT below), with the coasters in
//   previews/holder_paint_copper_glyphs.png  close-up of the copper glyph row (chosen scheme)
//   previews/holder_side.png            side view: the lean and the step up towards the back
// Run after holder.py:  npm install three playwright  (once), then  node render_holder.js
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const HERE = __dirname;
const THREE_DIR = path.dirname(path.dirname(require.resolve('three', { paths: [HERE, process.cwd(), '/tmp/r3'] })));

const COL = { holder: 0x4b5153, ring: 0x5d6466, cork: 0xb08a5a, epoxy: 0x2f7fd8, bg: 0xecebe6 };
// Paint schemes: colour, metalness and roughness for the holder body and its parts (fins, ramp, glyph rows)
const P = (c, metal = 0.1, rough = 0.7) => ({ c, metal, rough });
const PAINT = {
  gate:   { holder: P(0x4b5153), fins: P(0x4b5153), ramp: P(0x3c4244), glyphs: P(0x9aa2a5, 0.3, 0.5) },
  room:   { holder: P(0x8d8b85, 0.0, 0.95), fins: P(0x3b4045, 0.6, 0.45), ramp: P(0x3b4045, 0.6, 0.45), glyphs: P(0x2a2d30, 0.3, 0.6) },
  silver: { holder: P(0x1b1c1e, 0.1, 0.55), fins: P(0x1b1c1e, 0.1, 0.55), ramp: P(0xb9bfc0, 0.8, 0.35), glyphs: P(0xc8cdd0, 0.8, 0.3) },
  copper: { holder: P(0x4b5153), fins: P(0x4b5153), ramp: P(0x3c4244), glyphs: P(0xb26c44, 0.45, 0.55) },
  chevron:{ holder: P(0x1b1c1e, 0.1, 0.55), fins: P(0x2c2f31, 0.3, 0.5), ramp: P(0x2c2f31, 0.3, 0.5), glyphs: P(0xff6a1a, 0.0, 0.4, ) },
};
const PARTS = ['holder_fins', 'holder_ramp', 'holder_glyphs'];
const VIEWS = [
  { file: 'holder_with_coasters.png', meshes: ['holder', 'coasters', 'cork', 'epoxy'], cam: [-230, -190, 180], look: [50, 0, 55] },
  { file: 'holder_black.png', meshes: ['holder', 'coasters', 'cork', 'epoxy'], cam: [-230, -190, 180], look: [50, 0, 55], holder: 0x1b1c1e },
  ...Object.keys(PAINT).map(k => ({ file: `holder_paint_${k}.png`, meshes: ['holder', ...PARTS, 'coasters', 'cork', 'epoxy'],
    cam: [-215, -215, 150], look: [52, 0, 50], paint: PAINT[k] })),
  { file: 'holder_paint_copper_glyphs.png', meshes: ['holder', ...PARTS, 'coasters', 'cork', 'epoxy'],
    cam: [-60, -250, 120], look: [55, -40, 25], paint: PAINT.copper, fov: 26 },
  { file: 'holder_empty.png', meshes: ['holder'], cam: [-150, -170, 140], look: [45, 0, 25] },
  { file: 'holder_side.png', meshes: ['holder', 'coasters', 'cork', 'epoxy'], cam: [50, -380, 70], look: [50, 0, 70], ortho: 95 },
];

const page_html = `<!DOCTYPE html><html><body style="margin:0">
<script type="importmap">{"imports":{"three":"http://local/three/build/three.module.js","three/addons/":"http://local/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
window.render = async (view, col) => {
  const W = 1600, H = 1200;
  const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  r.setSize(W, H); r.setPixelRatio(1); document.body.innerHTML = ''; document.body.appendChild(r.domElement);
  r.shadowMap.enabled = true;
  const scene = new THREE.Scene(); scene.background = new THREE.Color(col.bg);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8478, 1.6));
  const sun = new THREE.DirectionalLight(0xffffff, 2.2); sun.position.set(-150, -250, 400); scene.add(sun);
  const fill = new THREE.DirectionalLight(0xffffff, 0.6); fill.position.set(300, 200, 150); scene.add(fill);
  const loader = new STLLoader();
  for (const name of view.meshes) {
    const url = name === 'holder' ? 'http://local/mesh/holder.stl' : 'http://local/mesh/_mesh/' + name + '.stl';
    const g = await loader.loadAsync(url); g.computeVertexNormals();
    const c = name === 'holder' && view.holder !== undefined ? view.holder : col[name === 'coasters' ? 'ring' : name];
    const pk = name.replace('holder_', '');
    if (view.paint && (name === 'holder' || name.startsWith('holder_'))) {
      const p = view.paint[name === 'holder' ? 'holder' : pk];
      // parts share faces with the body: draw them just in front so their colour wins
      const pm = new THREE.MeshStandardMaterial({ color: p.c, metalness: p.metal, roughness: p.rough, flatShading: true,
        polygonOffset: name !== 'holder', polygonOffsetFactor: -2, polygonOffsetUnits: -8 });
      if (pk === 'glyphs' && p.c === 0xff6a1a) { pm.emissive = new THREE.Color(0xff4a0a); pm.emissiveIntensity = 0.35; }
      scene.add(new THREE.Mesh(g, pm)); continue;
    }
    const m = name === 'epoxy'
      ? new THREE.MeshPhysicalMaterial({ color: col.epoxy, transparent: true, opacity: 0.55, roughness: 0.05, metalness: 0, clearcoat: 1 })
      : new THREE.MeshStandardMaterial({ color: c, roughness: name === 'cork' ? 0.95 : 0.6, metalness: name === 'cork' ? 0 : 0.15, flatShading: name === 'holder' });
    scene.add(new THREE.Mesh(g, m));
  }
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(2000, 2000), new THREE.MeshStandardMaterial({ color: 0xd8cbb4, roughness: 0.9 }));
  floor.position.z = -0.05; scene.add(floor);
  let cam;
  if (view.ortho) { const h = view.ortho; cam = new THREE.OrthographicCamera(-h * W / H, h * W / H, h, -h, 1, 2000); }
  else cam = new THREE.PerspectiveCamera(view.fov || 30, W / H, 1, 3000);
  cam.up.set(0, 0, 1); cam.position.set(...view.cam); cam.lookAt(...view.look);
  r.render(scene, cam);
  return r.domElement.toDataURL('image/png');
};
window.ready = true;
</script></body></html>`;

(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage();
  await page.route('http://local/**', route => {
    const u = new URL(route.request().url());
    let f;
    if (u.pathname.startsWith('/three/')) f = path.join(THREE_DIR, u.pathname.slice(7));
    else if (u.pathname.startsWith('/mesh/')) f = path.join(u.pathname === '/mesh/holder.stl' ? HERE : path.join(HERE, 'previews'), u.pathname.slice(6));
    else if (u.pathname === '/') return route.fulfill({ body: page_html, contentType: 'text/html' });
    route.fulfill({ body: fs.readFileSync(f), contentType: f.endsWith('.js') ? 'text/javascript' : 'application/octet-stream' });
  });
  page.on('console', m => { if (m.type() === 'error') console.error(m.text()); });
  await page.goto('http://local/');
  await page.waitForFunction('window.ready === true');
  for (const v of VIEWS) {
    const data = await page.evaluate(([v, c]) => window.render(v, c), [v, COL]);
    fs.writeFileSync(path.join(HERE, 'previews', v.file), Buffer.from(data.split(',')[1], 'base64'));
    console.log('previews/' + v.file);
  }
  await browser.close();
})();
