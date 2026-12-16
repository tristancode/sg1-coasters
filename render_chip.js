// 3/4 views of the poker chip coaster, rendered with three.js in headless Chromium.
//   previews/chip_hero.png    finished chip on its cork, from above at an angle
//   previews/chip_edge.png    low close-up of the edge spots and stripes wrapping down the side
//   previews/chip_stack.png   four chips stacked like poker chips, beside one lying flat
//   previews/chip_mould_4up.png  the 4-cavity mould master (needs mould_master_chip_4up.stl)
//   previews/chip_vs_v4.png   the chip beside the v4 coaster (needs sg1_coaster.stl)
// Run after poker_chip.py and render_chip.py (which makes the pool texture):
//   npm install three playwright  (once), then  node render_chip.js
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const HERE = __dirname;
const THREE_DIR = path.dirname(path.dirname(require.resolve('three', { paths: [HERE, process.cwd(), '/tmp/r3'] })));

// Paint: gate grey body, darker glyph track, light drybrushed glyphs, chevron-orange spots,
// grey chevron frames with amber lenses, pale metallic stripes
const PAINT = {
  body:    { c: 0x4b5153, metal: 0.15, rough: 0.65 },
  track:   { c: 0x30363a, metal: 0.1, rough: 0.7 },
  glyphs:  { c: 0x9aa2a5, metal: 0.3, rough: 0.5 },
  spots:   { c: 0xc4501f, metal: 0.05, rough: 0.55 },
  stripes: { c: 0xc9cdcf, metal: 0.5, rough: 0.4 },
  frames:  { c: 0x5d6264, metal: 0.4, rough: 0.5 },
  lenses:  { c: 0xffa040, metal: 0.0, rough: 0.3, glow: 0xff7a1a },
  cork:    { c: 0xb08a5a, metal: 0.0, rough: 0.95 },
};
const CHIP = ['body', 'track', 'glyphs', 'spots', 'stripes', 'frames', 'lenses', 'cork', 'pool'];
const VIEWS = [
  { file: 'chip_hero.png', chips: [[0, 0, 0, 0]], cam: [-95, -150, 135], look: [0, 0, 0], fov: 32 },
  { file: 'chip_edge.png', chips: [[0, 0, 0, 0]], cam: [-35, -105, 30], look: [-4, -38, 4], fov: 30 },
  { file: 'chip_stack.png', chips: [[-58, 0, 0, 0], [-58, 0, 7.7, 20], [-58, 0, 15.4, 50], [-58, 0, 23.1, 75], [58, 0, 0, 0]],
    cam: [-40, -250, 150], look: [0, 0, 10], fov: 34 },
  { file: 'chip_mould_4up.png', chips: [], master: 'mould_master_chip_4up.stl', cam: [-170, -260, 300], look: [0, 0, 0], fov: 34 },
  { file: 'chip_vs_v4.png', chips: [[-58, 0, 0, 0]], v4: [66, 0, 0], cam: [0, -230, 230], look: [5, 0, 0], fov: 34 },
];

const page_html = `<!DOCTYPE html><html><body style="margin:0">
<script type="importmap">{"imports":{"three":"http://local/three/build/three.module.js","three/addons/":"http://local/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
const loader = new STLLoader(), cache = {};
const geo = async n => cache[n] || (cache[n] = await loader.loadAsync('http://local/mesh/' + n).then(g => (g.computeVertexNormals(), g)));
window.render = async (view, PAINT, CHIP) => {
  const W = 1600, H = 1200;
  const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  r.setSize(W, H); r.setPixelRatio(1); document.body.innerHTML = ''; document.body.appendChild(r.domElement);
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0xecebe6);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8478, 1.5));
  const sun = new THREE.DirectionalLight(0xffffff, 2.2); sun.position.set(-150, -250, 400); scene.add(sun);
  const fill = new THREE.DirectionalLight(0xffffff, 0.6); fill.position.set(300, 200, 150); scene.add(fill);
  const pool = await new THREE.TextureLoader().loadAsync('http://local/mesh/chip_pool.png');
  pool.colorSpace = THREE.SRGBColorSpace;
  const mat = {};
  for (const [k, p] of Object.entries(PAINT)) {
    mat[k] = new THREE.MeshStandardMaterial({ color: p.c, metalness: p.metal, roughness: p.rough,
      polygonOffset: k !== 'body', polygonOffsetFactor: -2, polygonOffsetUnits: -8 });
    if (p.glow) { mat[k].emissive = new THREE.Color(p.glow); mat[k].emissiveIntensity = 0.5; }
  }
  mat.pool = new THREE.MeshPhysicalMaterial({ map: pool, roughness: 0.05, clearcoat: 1, clearcoatRoughness: 0.03 });
  for (const [x, y, z, rot] of view.chips) {
    const grp = new THREE.Group();
    for (const k of CHIP) {
      if (k === 'pool') {
        const d = new THREE.Mesh(new THREE.CircleGeometry(35.2, 128), mat.pool);
        d.position.z = 4.6; grp.add(d); continue;
      }
      grp.add(new THREE.Mesh(await geo(k === 'body' ? 'poker_chip.stl' : '_parts/chip_' + k + '.stl'), mat[k]));
    }
    grp.position.set(x, y, z + 2); grp.rotation.z = rot * Math.PI / 180; scene.add(grp);
  }
  if (view.master) {
    const m = new THREE.Mesh(await geo(view.master), new THREE.MeshStandardMaterial({ color: 0xd9d4c8, roughness: 0.6, metalness: 0 }));
    const box = new THREE.Box3().setFromObject(m); m.position.set(-(box.min.x + box.max.x) / 2, -(box.min.y + box.max.y) / 2, 0);
    scene.add(m);
  }
  if (view.v4) {
    const g = new THREE.Group();
    g.add(new THREE.Mesh(await geo('sg1_coaster.stl'), mat.body));
    const d = new THREE.Mesh(new THREE.CircleGeometry(41.7, 128), mat.pool); d.position.z = 4.6; g.add(d);
    const cork = new THREE.Mesh(new THREE.CylinderGeometry(57, 57, 2, 128), mat.cork); cork.rotation.x = Math.PI / 2; cork.position.z = -1; g.add(cork);
    g.position.set(view.v4[0], view.v4[1], view.v4[2] + 2); scene.add(g);
  }
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.MeshStandardMaterial({ color: 0xd8cbb4, roughness: 0.9 }));
  floor.position.z = -0.02; scene.add(floor);
  const cam = new THREE.PerspectiveCamera(view.fov || 30, W / H, 1, 3000);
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
    if (u.pathname === '/') return route.fulfill({ body: page_html, contentType: 'text/html' });
    let f;
    if (u.pathname.startsWith('/three/')) f = path.join(THREE_DIR, u.pathname.slice(7));
    else if (u.pathname === '/mesh/chip_pool.png') f = path.join(HERE, '_parts', 'chip_pool.png');
    else f = path.join(HERE, u.pathname.slice(6));
    route.fulfill({ body: fs.readFileSync(f), contentType: f.endsWith('.js') ? 'text/javascript' : f.endsWith('.png') ? 'image/png' : 'application/octet-stream' });
  });
  page.on('console', m => { if (m.type() === 'error') console.error(m.text()); });
  await page.goto('http://local/');
  await page.waitForFunction('window.ready === true');
  for (const v of VIEWS) {
    const data = await page.evaluate(([v, P, C]) => window.render(v, P, C), [v, PAINT, CHIP]);
    fs.writeFileSync(path.join(HERE, 'previews', v.file), Buffer.from(data.split(',')[1], 'base64'));
    console.log('previews/' + v.file);
  }
  await browser.close();
})();
