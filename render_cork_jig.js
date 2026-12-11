// Previews of the cork cutting jig, rendered with three.js in headless Chromium (same set-up as render_holder.js).
//   previews/cork_jig_in_use.png   an A4 cork sheet: one ring cut and lifted out, the jig on the second
//   previews/cork_jig.png          the jig alone
// Run after cork_jig.py:  npm install three playwright  (once), then  node render_cork_jig.js
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const HERE = __dirname;
const THREE_DIR = path.dirname(path.dirname(require.resolve('three', { paths: [HERE, process.cwd(), '/tmp/r3'] })));

const COL = { jig: 0x4b5153, cork_sheet: 0xb08a5a, cork_ring: 0xb08a5a, bg: 0xecebe6 };
const VIEWS = [
  { file: 'cork_jig_in_use.png', meshes: ['cork_sheet', 'cork_ring', 'cork_jig_placed'], cam: [-120, -330, 330], look: [150, 140, 0] },
  { file: 'cork_jig.png', meshes: ['cork_jig'], cam: [-115, -145, 115], look: [0, 0, 2] },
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
  const scene = new THREE.Scene(); scene.background = new THREE.Color(col.bg);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8478, 1.6));
  const sun = new THREE.DirectionalLight(0xffffff, 2.2); sun.position.set(-150, -250, 400); scene.add(sun);
  const fill = new THREE.DirectionalLight(0xffffff, 0.6); fill.position.set(300, 200, 150); scene.add(fill);
  const loader = new STLLoader();
  for (const name of view.meshes) {
    const url = name === 'cork_jig' ? 'http://local/mesh/cork_jig.stl' : 'http://local/mesh/_mesh/' + name + '.stl';
    const g = await loader.loadAsync(url); g.computeVertexNormals();
    const isCork = name.startsWith('cork_s') || name === 'cork_ring';
    const m = new THREE.MeshStandardMaterial({ color: isCork ? col[name] : col.jig, roughness: isCork ? 0.95 : 0.6,
                                               metalness: isCork ? 0 : 0.15, flatShading: true });
    scene.add(new THREE.Mesh(g, m));
  }
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.MeshStandardMaterial({ color: 0x3d6b4f, roughness: 0.9 }));
  floor.position.z = -0.05; scene.add(floor);
  const cam = new THREE.PerspectiveCamera(30, W / H, 1, 3000);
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
    else if (u.pathname.startsWith('/mesh/')) f = path.join(u.pathname === '/mesh/cork_jig.stl' ? HERE : path.join(HERE, 'previews'), u.pathname.slice(6));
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
