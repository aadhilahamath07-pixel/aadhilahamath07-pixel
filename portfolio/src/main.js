import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import './style.css';

const PROJECTS = [
  {
    id: 'pythonmind',
    num: '01 / FLAGSHIP AI/ML',
    title: 'PythonMind',
    color: '#7CFFCB',
    lang: 'Python',
    desc: 'A small language-model research project with a custom PyTorch decoder-only Transformer core, BPE tokenization, evaluation suite, and pretrained Qwen2.5-Coder-0.5B-Instruct Pro track.',
    flow: 'Dataset → Tokenizer → Transformer → Checkpoint → Generation → Evaluation',
    tags: ['PyTorch', 'Decoder-Only', 'BPE', 'Benchmarks'],
    url: 'https://github.com/aadhilahamath07-pixel/pythonmind',
    liveUrl: 'https://python34aadhil.streamlit.app/',
    sculpture: 'layers',
    localPos: [-8.4, 0, 1.5],
  },
  {
    id: 'Legioners-Project',
    num: '02 / FULL-STACK CV',
    title: 'Legioners-Project',
    color: '#23C8F5',
    lang: 'Python',
    desc: 'A road-inspection prototype connecting YOLO-based pothole detection and a FastAPI backend with a React/Vite inspection dashboard and SQLite records.',
    flow: 'Image → Detection API → Inspection Record → Prioritization → Dashboard',
    tags: ['FastAPI', 'YOLO', 'React/Vite', 'SQLite'],
    url: 'https://github.com/aadhilahamath07-pixel/Legioners-Project',
    sculpture: 'box',
    localPos: [-4.2, 0, -2.2],
  },
  {
    id: 'jarvis',
    num: '03 / ASSISTANT SYSTEMS',
    title: 'JARVIS',
    color: '#A78BFA',
    lang: 'Python',
    desc: 'Private, local-first personal AI assistant under active development — provider-based Ollama intelligence layer, persistent memory, and optional voice interaction.',
    flow: 'User I/O → Orchestrator → Ollama LLM + Memory → Tools → Response',
    tags: ['Ollama', 'Memory', 'Voice I/O', 'Private Repo'],
    url: null,
    sculpture: 'hub',
    localPos: [0, 0, 1.8],
  },
  {
    id: 'AlCu-Laser-Welding-ML',
    num: '04 / APPLIED RESEARCH',
    title: 'Al–Cu Welding ML',
    color: '#FBBF24',
    lang: 'Jupyter Notebook',
    desc: 'Source-aware machine-learning workflow for aluminium–copper laser-welding data with provenance checks, target suitability analysis, and grouped validation.',
    flow: 'Literature → Provenance → Audit → Dataset → Grouped Eval → Limits',
    tags: ['ML Research', 'Provenance', 'Grouped CV', 'Jupyter'],
    url: 'https://github.com/aadhilahamath07-pixel/AlCu-Laser-Welding-ML',
    sculpture: 'prism',
    localPos: [4.2, 0, -2.2],
  },
  {
    id: 'python-slm',
    num: '05 / COMPACT MODELS',
    title: 'PySLM',
    color: '#5EEAD4',
    lang: 'Python',
    desc: 'Exploring compact decoder-only language models, pretrained comparisons, prompt design, and CPU-friendly Python inference workflows.',
    flow: 'Prompt → Compact Decoder → Validation → Comparison',
    tags: ['SLM', 'CPU Inference', 'PyTorch', 'Prompts'],
    url: 'https://github.com/aadhilahamath07-pixel/python-slm',
    sculpture: 'chip',
    localPos: [8.4, 0, 1.5],
  },
];

// Spatial centers for the 4 cinematic zones
const ZONES = {
  overview: new THREE.Vector3(0, 0, 0),
  city: new THREE.Vector3(34, 0, 0),
  projects: new THREE.Vector3(0, 0, 32),
  languages: new THREE.Vector3(-34, 0, 0),
};

const CAM_PRESETS = {
  overview: { pos: new THREE.Vector3(2.8, 1.6, 9.6), target: new THREE.Vector3(-1.4, 0.2, 0) },
  city: { pos: new THREE.Vector3(44.5, 11.8, 16.5), target: new THREE.Vector3(32.5, 1.4, 0) },
  projects: { pos: new THREE.Vector3(0, 7.6, 47.5), target: new THREE.Vector3(0, 1.4, 32) },
  languages: { pos: new THREE.Vector3(-26.5, 5.2, 11.8), target: new THREE.Vector3(-35.2, 1.2, 0) },
};

const canvas = document.getElementById('scene');
const tooltipEl = document.getElementById('tooltip');
const drawerEl = document.getElementById('drawer');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// Renderer
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.18;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color('#040814');
scene.fog = new THREE.FogExp2('#040814', 0.0175);

const camera = new THREE.PerspectiveCamera(44, window.innerWidth / window.innerHeight, 0.1, 220);
camera.position.copy(CAM_PRESETS.overview.pos);

const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.maxPolarAngle = Math.PI * 0.49;
controls.minDistance = 4.5;
controls.maxDistance = 42;
controls.target.copy(CAM_PRESETS.overview.target);

// Studio Lighting
scene.add(new THREE.HemisphereLight('#a4d8ff', '#071022', 0.75));
const keyLight = new THREE.DirectionalLight('#dffaf4', 1.65);
keyLight.position.set(16, 22, 18);
scene.add(keyLight);

const cyanRim = new THREE.PointLight('#23C8F5', 45, 55, 1.6);
cyanRim.position.set(-14, 10, -8);
scene.add(cyanRim);

const emeraldGlow = new THREE.PointLight('#7CFFCB', 38, 46, 1.6);
emeraldGlow.position.set(34, 8, 6);
scene.add(emeraldGlow);

const violetFill = new THREE.PointLight('#A78BFA', 34, 46, 1.6);
violetFill.position.set(0, 7, 36);
scene.add(violetFill);

// Global Subtle Starfield
{
  const count = 1600;
  const pos = new Float32Array(count * 3);
  const cols = new Float32Array(count * 3);
  const palette = [new THREE.Color('#7CFFCB'), new THREE.Color('#23C8F5'), new THREE.Color('#A78BFA'), new THREE.Color('#d8eefb')];
  for (let i = 0; i < count; i++) {
    pos[i * 3] = (Math.random() - 0.5) * 180;
    pos[i * 3 + 1] = Math.random() * 68 - 10;
    pos[i * 3 + 2] = (Math.random() - 0.5) * 180;
    const c = palette[i % palette.length];
    cols[i * 3] = c.r;
    cols[i * 3 + 1] = c.g;
    cols[i * 3 + 2] = c.b;
  }
  const sGeo = new THREE.BufferGeometry();
  sGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  sGeo.setAttribute('color', new THREE.BufferAttribute(cols, 3));
  const sMat = new THREE.PointsMaterial({ size: 0.22, vertexColors: true, transparent: true, opacity: 0.72, depthWrite: false });
  const stars = new THREE.Points(sGeo, sMat);
  scene.add(stars);
}

// Expansive Reflective Floor Grid
const floorPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(240, 240),
  new THREE.MeshStandardMaterial({ color: '#050b18', metalness: 0.85, roughness: 0.32 })
);
floorPlane.rotation.x = -Math.PI / 2;
floorPlane.position.y = -2.2;
scene.add(floorPlane);

const floorGrid = new THREE.GridHelper(180, 90, '#1e4b66', '#0d2236');
floorGrid.position.y = -2.18;
floorGrid.material.transparent = true;
floorGrid.material.opacity = 0.55;
scene.add(floorGrid);

// ==================== ZONE 1: OVERVIEW NEURAL CORE ====================
const coreGroup = new THREE.Group();
coreGroup.position.set(2.4, 0.75, 0);
scene.add(coreGroup);

const innerCore = new THREE.Mesh(
  new THREE.IcosahedronGeometry(1.18, 2),
  new THREE.MeshStandardMaterial({
    color: '#0e6d7e',
    emissive: '#1ee6c2',
    emissiveIntensity: 0.85,
    metalness: 0.4,
    roughness: 0.2,
    transparent: true,
    opacity: 0.9,
  })
);
coreGroup.add(innerCore);

const wireShell = new THREE.Mesh(
  new THREE.IcosahedronGeometry(1.62, 2),
  new THREE.MeshBasicMaterial({ color: '#7CFFCB', wireframe: true, transparent: true, opacity: 0.28 })
);
coreGroup.add(wireShell);

const glassShell = new THREE.Mesh(
  new THREE.SphereGeometry(1.88, 36, 36),
  new THREE.MeshPhysicalMaterial({
    color: '#23C8F5',
    roughness: 0.14,
    metalness: 0.1,
    transmission: 0.72,
    transparent: true,
    opacity: 0.28,
    thickness: 0.8,
  })
);
coreGroup.add(glassShell);

const orbitRings = [];
const ringSpecs = [
  { r: 2.55, tube: 0.032, col: '#7CFFCB', tilt: [Math.PI * 0.42, 0.22, 0] },
  { r: 2.95, tube: 0.026, col: '#23C8F5', tilt: [-Math.PI * 0.36, 0.48, 0.2] },
  { r: 3.35, tube: 0.02, col: '#A78BFA', tilt: [Math.PI * 0.28, -0.4, 0.3] },
];
for (const spec of ringSpecs) {
  const pivot = new THREE.Group();
  pivot.rotation.set(spec.tilt[0], spec.tilt[1], spec.tilt[2]);
  const mesh = new THREE.Mesh(
    new THREE.TorusGeometry(spec.r, spec.tube, 16, 110),
    new THREE.MeshStandardMaterial({ color: spec.col, emissive: spec.col, emissiveIntensity: 0.65, metalness: 0.8, roughness: 0.2 })
  );
  pivot.add(mesh);
  const sat = new THREE.Mesh(
    new THREE.SphereGeometry(0.11, 16, 16),
    new THREE.MeshBasicMaterial({ color: '#ffffff' })
  );
  sat.position.set(spec.r, 0, 0);
  pivot.add(sat);
  coreGroup.add(pivot);
  orbitRings.push(pivot);
}

// ==================== ZONE 2: INTERACTIVE 3D CONTRIBUTION CITY ====================
const cityGroup = new THREE.Group();
cityGroup.position.copy(ZONES.city);
scene.add(cityGroup);

const cityDeck = new THREE.Mesh(
  new THREE.BoxGeometry(20.6, 0.36, 7.6),
  new THREE.MeshStandardMaterial({ color: '#091526', metalness: 0.72, roughness: 0.34 })
);
cityDeck.position.y = -0.18;
cityGroup.add(cityDeck);

const deckEdge = new THREE.LineSegments(
  new THREE.EdgesGeometry(new THREE.BoxGeometry(20.65, 0.38, 7.65)),
  new THREE.LineBasicMaterial({ color: '#23C8F5', transparent: true, opacity: 0.45 })
);
deckEdge.position.y = -0.18;
cityGroup.add(deckEdge);

const cityBars = [];
const barGeo = new THREE.BoxGeometry(0.6, 1, 0.6);

function colorForRatio(r) {
  if (r <= 0.001) return new THREE.Color('#0f2638');
  if (r < 0.3) return new THREE.Color('#0a7b89');
  if (r < 0.6) return new THREE.Color('#12c5b2');
  return new THREE.Color('#7CFFCB');
}

function buildContributionCity(weeks) {
  // Clear prior bars if reloaded
  for (const b of cityBars) cityGroup.remove(b);
  cityBars.length = 0;

  let flatMax = 1;
  if (weeks && weeks.length) {
    for (const w of weeks) {
      for (const d of w) {
        if (d.count > flatMax) flatMax = d.count;
      }
    }
  }

  const cols = weeks && weeks.length ? weeks.length : 26;
  const rows = 7;
  const stepX = 0.74;
  const stepZ = 0.92;
  const startX = -((cols - 1) * stepX) / 2;
  const startZ = -((rows - 1) * stepZ) / 2;

  for (let c = 0; c < cols; c++) {
    for (let r = 0; r < rows; r++) {
      const dayObj = weeks && weeks[c] && weeks[c][r] ? weeks[c][r] : { date: 'Sync pending', count: 0 };
      const cnt = dayObj.count || 0;
      const ratio = cnt === 0 ? 0 : Math.min(1, 0.14 + 0.86 * Math.sqrt(cnt / flatMax));
      const targetH = cnt === 0 ? 0.14 : 0.45 + ratio * 5.6;
      const col = colorForRatio(ratio);

      const mat = new THREE.MeshStandardMaterial({
        color: col,
        emissive: col,
        emissiveIntensity: cnt === 0 ? 0.05 : 0.3 + ratio * 0.45,
        metalness: 0.45,
        roughness: 0.28,
      });
      const mesh = new THREE.Mesh(barGeo, mat);
      mesh.position.set(startX + c * stepX, targetH / 2, startZ + r * stepZ);
      mesh.scale.set(1, 0.01, 1);
      mesh.userData = {
        kind: 'cityBar',
        date: dayObj.date,
        count: cnt,
        targetH,
        baseEmissive: mat.emissiveIntensity,
        delay: c * 0.03 + r * 0.02,
      };
      cityGroup.add(mesh);
      cityBars.push(mesh);
    }
  }
}

// ==================== ZONE 3: INTERACTIVE 3D PROJECT ARCHIPELAGO ====================
const projectsGroup = new THREE.Group();
projectsGroup.position.copy(ZONES.projects);
scene.add(projectsGroup);

const projectSculptures = [];
const projectHitboxes = [];

function createSculpture(kind, hex) {
  const g = new THREE.Group();
  const c = new THREE.Color(hex);
  const matSolid = new THREE.MeshStandardMaterial({
    color: c,
    emissive: c,
    emissiveIntensity: 0.28,
    metalness: 0.55,
    roughness: 0.25,
    transparent: true,
    opacity: 0.86,
  });
  const matWire = new THREE.MeshBasicMaterial({ color: c, wireframe: true, transparent: true, opacity: 0.55 });

  // Pedestal disc
  const base = new THREE.Mesh(
    new THREE.CylinderGeometry(1.72, 1.92, 0.24, 32),
    new THREE.MeshStandardMaterial({ color: '#0a182b', metalness: 0.72, roughness: 0.32 })
  );
  base.position.y = -0.12;
  g.add(base);

  const rim = new THREE.Mesh(
    new THREE.TorusGeometry(1.72, 0.028, 12, 64),
    new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.72 })
  );
  rim.rotation.x = Math.PI / 2;
  rim.position.y = 0.01;
  g.add(rim);

  const hero = new THREE.Group();
  hero.position.y = 1.65;
  g.add(hero);

  if (kind === 'layers') {
    for (let i = 0; i < 4; i++) {
      const slab = new THREE.Mesh(new THREE.BoxGeometry(1.8 - i * 0.1, 0.22, 1.8 - i * 0.1), matSolid);
      slab.position.y = (i - 1.5) * 0.56;
      hero.add(slab);
    }
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 2.5, 16), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.55 }));
    hero.add(beam);
  } else if (kind === 'box') {
    const road = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.16, 1.5), new THREE.MeshStandardMaterial({ color: '#13283d', metalness: 0.6, roughness: 0.4 }));
    road.position.y = -0.65;
    hero.add(road);
    const bbox = new THREE.Mesh(new THREE.BoxGeometry(1.25, 1.1, 1.05), matWire);
    bbox.position.set(-0.25, -0.05, 0);
    hero.add(bbox);
    const dash = new THREE.Mesh(new THREE.BoxGeometry(0.75, 1.25, 0.16), matSolid);
    dash.position.set(0.72, 0.1, -0.2);
    hero.add(dash);
  } else if (kind === 'hub') {
    const core = new THREE.Mesh(new THREE.OctahedronGeometry(0.72, 0), matSolid);
    hero.add(core);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(1.32, 0.025, 12, 64), matWire);
    ring.rotation.x = Math.PI * 0.36;
    hero.add(ring);
    for (let i = 0; i < 4; i++) {
      const a = (i * Math.PI) / 2;
      const sat = new THREE.Mesh(new THREE.SphereGeometry(0.18, 16, 16), matSolid);
      sat.position.set(Math.cos(a) * 1.32, Math.sin(a) * 0.5, Math.sin(a) * 1.05);
      hero.add(sat);
    }
  } else if (kind === 'prism') {
    for (let i = 0; i < 3; i++) {
      const bar = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.65 + i * 0.55, 0.38), matSolid);
      bar.position.set((i - 1) * 0.62, -0.8 + (0.65 + i * 0.55) / 2, 0);
      hero.add(bar);
    }
    const plane = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.08, 1.2), matWire);
    plane.position.y = -0.85;
    hero.add(plane);
  } else {
    const b1 = new THREE.Mesh(new THREE.BoxGeometry(1.05, 1.05, 1.05), matSolid);
    b1.position.set(-0.55, -0.1, 0);
    const b2 = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.72, 0.72), matWire);
    b2.position.set(0.62, 0.25, 0.15);
    hero.add(b1, b2);
  }

  g.userData.hero = hero;
  return g;
}

for (const proj of PROJECTS) {
  const sc = createSculpture(proj.sculpture, proj.color);
  sc.position.set(proj.localPos[0], proj.localPos[1], proj.localPos[2]);
  projectsGroup.add(sc);
  projectSculptures.push({ proj, group: sc });

  // Invisible generous click hitbox
  const hit = new THREE.Mesh(
    new THREE.CylinderGeometry(1.9, 1.9, 3.6, 16),
    new THREE.MeshBasicMaterial({ visible: false })
  );
  hit.position.set(proj.localPos[0], 1.5, proj.localPos[2]);
  hit.userData = { kind: 'project', proj };
  projectsGroup.add(hit);
  projectHitboxes.push(hit);
}

// Subtle connecting laser paths linking the archipelago
{
  const pts = PROJECTS.map((p) => new THREE.Vector3(p.localPos[0], 0.05, p.localPos[2]));
  const curve = new THREE.CatmullRomCurve3(pts);
  const line = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(curve.getPoints(80)),
    new THREE.LineBasicMaterial({ color: '#7CFFCB', transparent: true, opacity: 0.35 })
  );
  projectsGroup.add(line);
}

// ==================== ZONE 4: INTERACTIVE 3D LANGUAGE RINGS ====================
const langGroup = new THREE.Group();
langGroup.position.set(ZONES.languages.x + 1.8, 1.25, 0);
scene.add(langGroup);

const langMeshes = [];
let activeLangName = null;

function buildLanguageRings(langs) {
  for (const m of langMeshes) langGroup.remove(m.mesh);
  langMeshes.length = 0;

  const list = langs && langs.length ? langs.slice(0, 5) : [
    { name: 'Python', pct: 50, color: '#7CFFCB' },
    { name: 'Jupyter Notebook', pct: 24, color: '#FBBF24' },
    { name: 'HTML', pct: 15, color: '#FB923C' },
    { name: 'JavaScript', pct: 6, color: '#FDE047' },
  ];

  list.forEach((lg, i) => {
    const r = 3.2 - i * 0.52;
    const pct = lg.pct == null ? Math.max(12, 65 - i * 14) : lg.pct;
    const arc = Math.max(0.28, Math.min(Math.PI * 1.92, (pct / 100) * Math.PI * 2));
    const col = new THREE.Color(lg.color || '#23C8F5');
    const mat = new THREE.MeshStandardMaterial({
      color: col,
      emissive: col,
      emissiveIntensity: 0.45,
      metalness: 0.65,
      roughness: 0.22,
      transparent: true,
      opacity: 0.92,
    });
    const mesh = new THREE.Mesh(new THREE.TorusGeometry(r, 0.14, 18, 96, arc), mat);
    mesh.rotation.x = Math.PI * 0.34;
    mesh.rotation.z = i * 0.4;
    mesh.userData = { kind: 'langRing', lang: lg };
    langGroup.add(mesh);
    langMeshes.push({ lang: lg, mesh, baseEmissive: 0.45 });
  });
}

// ==================== CAMERA TRANSITIONS ====================
let currentView = 'overview';
let transition = null;

function glideCamera(pos, target, dur = 1.05) {
  transition = {
    startPos: camera.position.clone(),
    endPos: pos.clone(),
    startTarget: controls.target.clone(),
    endTarget: target.clone(),
    t: 0,
    dur,
  };
}

function setView(view) {
  currentView = view;
  document.querySelectorAll('.view-btn').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.view === view);
  });
  ['overview', 'city', 'languages'].forEach((v) => {
    document.getElementById(`hud-${v}`)?.classList.toggle('hidden', v !== view);
  });
  document.getElementById('hud-projects')?.classList.toggle('hidden', view !== 'projects');
  if (view !== 'projects') closeDrawer();
  glideCamera(CAM_PRESETS[view].pos, CAM_PRESETS[view].target);
}

document.querySelectorAll('.view-btn').forEach((btn) => {
  btn.addEventListener('click', () => setView(btn.dataset.view));
});
document.querySelectorAll('[data-goto]').forEach((btn) => {
  btn.addEventListener('click', () => setView(btn.dataset.goto));
});

// ==================== INSPECTOR DRAWER ====================
let githubData = null;

function openProject(proj) {
  setView('projects');
  const worldPos = new THREE.Vector3(
    ZONES.projects.x + proj.localPos[0],
    1.55,
    ZONES.projects.z + proj.localPos[2]
  );
  glideCamera(new THREE.Vector3(worldPos.x - 1.2, 3.8, worldPos.z + 6.4), new THREE.Vector3(worldPos.x + 1.0, 1.5, worldPos.z), 0.95);

  document.querySelectorAll('.p-pill').forEach((el) => el.classList.toggle('active', el.dataset.id === proj.id));

  const liveRepo = githubData?.repos?.[proj.id];
  document.getElementById('d-num').textContent = proj.num;
  document.getElementById('d-num').style.color = proj.color;
  document.getElementById('d-title').textContent = proj.title;
  document.getElementById('d-desc').textContent = proj.desc;
  document.getElementById('d-flow').textContent = proj.flow;

  const tagsEl = document.getElementById('d-tags');
  tagsEl.innerHTML = proj.tags.map((t) => `<span class="d-tag">${t}</span>`).join('');

  const metaParts = [proj.lang];
  if (liveRepo && typeof liveRepo.stars === 'number') metaParts.push(`★ ${liveRepo.stars} stars`);
  if (liveRepo && liveRepo.pushed_at) metaParts.push(`Last push: ${liveRepo.pushed_at}`);
  if (!proj.url) metaParts.push('Private repository · active development');
  document.getElementById('d-meta').textContent = metaParts.join('  ·  ');

  const acts = document.getElementById('d-actions');
  acts.innerHTML = '';
  if (proj.url) {
    acts.insertAdjacentHTML('beforeend', `<a class="btn-primary" href="${proj.url}" target="_blank" rel="noreferrer">Open Repository ↗</a>`);
  }
  if (proj.liveUrl) {
    acts.insertAdjacentHTML('beforeend', `<a class="btn-secondary" href="${proj.liveUrl}" target="_blank" rel="noreferrer">Live App ↗</a>`);
  }
  drawerEl.classList.remove('hidden');
}

function closeDrawer() {
  drawerEl.classList.add('hidden');
  document.querySelectorAll('.p-pill').forEach((el) => el.classList.remove('active'));
}
document.getElementById('drawer-close').addEventListener('click', closeDrawer);

// Build project pills
const pillsEl = document.getElementById('project-pills');
for (const proj of PROJECTS) {
  const b = document.createElement('button');
  b.className = 'p-pill';
  b.dataset.id = proj.id;
  b.style.setProperty('--pill-col', proj.color);
  b.innerHTML = `<span class="p-dot"></span>${proj.title}`;
  b.addEventListener('click', () => openProject(proj));
  pillsEl.appendChild(b);
}

// ==================== LANGUAGE SELECTION ====================
function highlightLanguage(name) {
  activeLangName = activeLangName === name ? null : name;
  document.querySelectorAll('.lang-row').forEach((r) => {
    r.classList.toggle('active', r.dataset.lang === activeLangName);
  });
  for (const item of langMeshes) {
    const isHit = !activeLangName || item.lang.name === activeLangName;
    item.mesh.material.opacity = isHit ? 0.96 : 0.22;
    item.mesh.material.emissiveIntensity = isHit && activeLangName ? 0.95 : item.baseEmissive;
  }
  const matchEl = document.getElementById('lang-matches');
  if (!activeLangName) {
    matchEl.textContent = '';
    return;
  }
  const matches = PROJECTS.filter((p) => p.lang.toLowerCase().includes(activeLangName.toLowerCase().split(' ')[0]));
  matchEl.textContent = matches.length
    ? `Featured projects using ${activeLangName}: ${matches.map((m) => m.title).join(', ')}`
    : `Used across repositories on GitHub.`;
}

function populateLanguageList(langs) {
  const listEl = document.getElementById('lang-list');
  listEl.innerHTML = '';
  const src = langs && langs.length ? langs.slice(0, 5) : [
    { name: 'Python', pct: null, color: '#7CFFCB' },
    { name: 'Jupyter Notebook', pct: null, color: '#FBBF24' },
    { name: 'HTML', pct: null, color: '#FB923C' },
    { name: 'JavaScript', pct: null, color: '#FDE047' },
  ];
  for (const lg of src) {
    const btn = document.createElement('button');
    btn.className = 'lang-row';
    btn.dataset.lang = lg.name;
    btn.style.setProperty('--lc', lg.color || '#23C8F5');
    const disp = lg.name === 'Jupyter Notebook' ? 'Jupyter' : lg.name;
    const pctTxt = lg.pct != null ? `${lg.pct.toFixed(1)}%` : '—';
    const w = lg.pct != null ? Math.max(4, lg.pct) : 0;
    btn.innerHTML = `
      <div class="lang-top"><span>${disp}</span><span>${pctTxt}</span></div>
      <div class="lang-track"><div class="lang-fill" style="width:${w}%"></div></div>
    `;
    btn.addEventListener('click', () => highlightLanguage(lg.name));
    listEl.appendChild(btn);
  }
}

// ==================== LOAD LIVE GITHUB SNAPSHOT ====================
async function initData() {
  try {
    const res = await fetch('./github-data.json', { cache: 'no-store' });
    if (res.ok) githubData = await res.json();
  } catch {
    githubData = null;
  }
  const d = githubData || {};
  document.getElementById('stat-commits').textContent = d.contributions_year != null ? d.contributions_year.toLocaleString() : '—';
  document.getElementById('stat-repos').textContent = d.public_repos != null ? String(d.public_repos) : '—';
  document.getElementById('stat-prs').textContent = d.prs != null ? String(d.prs) : '—';
  document.getElementById('stat-stars').textContent = d.total_stars != null ? String(d.total_stars) : '—';
  document.getElementById('city-total').textContent = d.contributions_year != null ? d.contributions_year.toLocaleString() : '—';
  document.getElementById('city-cur').textContent = d.current_streak != null ? `${d.current_streak}d` : '—';
  document.getElementById('city-long').textContent = d.longest_streak != null ? `${d.longest_streak}d` : '—';
  document.getElementById('city-peak').textContent = d.max_day_count != null ? String(d.max_day_count) : '—';
  document.getElementById('updated-at').textContent = d.updated_utc ? `Live snapshot · ${d.updated_utc}` : 'Run GitHub Actions to sync live data';

  buildContributionCity(d.calendar_weeks);
  buildLanguageRings(d.languages);
  populateLanguageList(d.languages);
}
initData();

// ==================== RAYCASTING & SMOOTH PARALLAX ====================
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2(-10, -10);
let hoveredBar = null;
let pointerClient = { x: 0, y: 0 };
let tiltTarget = { x: 0, y: 0 };
let tiltCur = { x: 0, y: 0 };
const tiltCard = document.querySelector('.tilt-card');

window.addEventListener('pointermove', (e) => {
  pointer.x = (e.clientX / window.innerWidth) * 2 - 1;
  pointer.y = -(e.clientY / window.innerHeight) * 2 + 1;
  pointerClient.x = e.clientX;
  pointerClient.y = e.clientY;
  tiltTarget.x = -pointer.y * 3.2;
  tiltTarget.y = pointer.x * 3.6;
});

window.addEventListener('click', (e) => {
  if (e.target !== canvas) return;
  raycaster.setFromCamera(pointer, camera);
  const projHits = raycaster.intersectObjects(projectHitboxes, false);
  if (projHits.length) {
    openProject(projHits[0].object.userData.proj);
    return;
  }
  const langHits = raycaster.intersectObjects(langMeshes.map((m) => m.mesh), false);
  if (langHits.length) {
    highlightLanguage(langHits[0].object.userData.lang.name);
  }
});

// ==================== RESIZE & RENDER LOOP ====================
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();

function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  const t = clock.elapsedTime;

  // Smooth cinematic camera glide
  if (transition) {
    transition.t += dt / transition.dur;
    const p = Math.min(1, transition.t);
    const ease = 1 - Math.pow(1 - p, 3);
    camera.position.lerpVectors(transition.startPos, transition.endPos, ease);
    controls.target.lerpVectors(transition.startTarget, transition.endTarget, ease);
    if (p >= 1) transition = null;
  }

  controls.update();

  // Gentle steady animations ONLY on 3D geometry (zero text shaking!)
  if (!reducedMotion) {
    innerCore.rotation.y = t * 0.22;
    wireShell.rotation.y = -t * 0.14;
    wireShell.rotation.x = t * 0.08;
    orbitRings[0].rotation.z = t * 0.26;
    orbitRings[1].rotation.z = -t * 0.19;
    orbitRings[2].rotation.z = t * 0.15;

    for (let i = 0; i < projectSculptures.length; i++) {
      const h = projectSculptures[i].group.userData.hero;
      h.rotation.y = t * 0.24 + i * 0.8;
    }

    for (let i = 0; i < langMeshes.length; i++) {
      langMeshes[i].mesh.rotation.z += dt * (i % 2 === 0 ? 0.12 : -0.1);
    }

    // Smooth one-time rise of 3D Contribution City towers
    for (const bar of cityBars) {
      const ud = bar.userData;
      const targetScale = ud.targetH;
      if (Math.abs(bar.scale.y - targetScale) > 0.005 && t > ud.delay) {
        bar.scale.y += (targetScale - bar.scale.y) * Math.min(1, dt * 4.5);
        bar.position.y = bar.scale.y / 2;
      }
    }

    // Silky damped mouse-tilt on overview portrait card
    if (tiltCard && currentView === 'overview') {
      tiltCur.x += (tiltTarget.x - tiltCur.x) * 0.06;
      tiltCur.y += (tiltTarget.y - tiltCur.y) * 0.06;
      tiltCard.style.transform = `perspective(1100px) rotateX(${tiltCur.x.toFixed(2)}deg) rotateY(${tiltCur.y.toFixed(2)}deg)`;
    }
  } else {
    for (const bar of cityBars) {
      bar.scale.y = bar.userData.targetH;
      bar.position.y = bar.scale.y / 2;
    }
  }

  // Raycast hover tooltips
  raycaster.setFromCamera(pointer, camera);
  const cityHits = currentView === 'city' ? raycaster.intersectObjects(cityBars, false) : [];
  if (hoveredBar && (!cityHits.length || cityHits[0].object !== hoveredBar)) {
    hoveredBar.material.emissiveIntensity = hoveredBar.userData.baseEmissive;
    hoveredBar = null;
  }
  if (cityHits.length) {
    hoveredBar = cityHits[0].object;
    hoveredBar.material.emissiveIntensity = 1.25;
    const { date, count } = hoveredBar.userData;
    tooltipEl.textContent = `${date}  ·  ${count} ${count === 1 ? 'commit' : 'commits'}`;
    tooltipEl.style.left = `${pointerClient.x + 14}px`;
    tooltipEl.style.top = `${pointerClient.y - 34}px`;
    tooltipEl.classList.remove('hidden');
    canvas.style.cursor = 'pointer';
  } else {
    const pHits = currentView === 'projects' ? raycaster.intersectObjects(projectHitboxes, false) : [];
    if (pHits.length) {
      const p = pHits[0].object.userData.proj;
      tooltipEl.textContent = `${p.title}  ·  click to inspect`;
      tooltipEl.style.left = `${pointerClient.x + 14}px`;
      tooltipEl.style.top = `${pointerClient.y - 34}px`;
      tooltipEl.classList.remove('hidden');
      canvas.style.cursor = 'pointer';
    } else {
      tooltipEl.classList.add('hidden');
      canvas.style.cursor = 'grab';
    }
  }

  renderer.render(scene, camera);
}

animate();
