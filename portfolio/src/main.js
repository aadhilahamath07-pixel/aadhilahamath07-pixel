import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import './style.css';

const PROJECTS = [
  {
    id: 'pythonmind',
    num: '01 / FLAGSHIP AI/ML',
    title: 'PythonMind',
    color: '#FF6B8B',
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
    color: '#FF9EB5',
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
    color: '#F472B6',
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
    color: '#FF4D6D',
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
    color: '#FDA4AF',
    lang: 'Python',
    desc: 'Exploring compact decoder-only language models, pretrained comparisons, prompt design, and CPU-friendly Python inference workflows.',
    flow: 'Prompt → Compact Decoder → Validation → Comparison',
    tags: ['SLM', 'CPU Inference', 'PyTorch', 'Prompts'],
    url: 'https://github.com/aadhilahamath07-pixel/python-slm',
    sculpture: 'chip',
    localPos: [8.4, 0, 1.5],
  },
];

const THEME_PALETTES = {
  rose: {
    label: 'Rose',
    bg: '#24141d',
    fog: '#24141d',
    floor: '#2b1622',
    gridA: '#ff7c9c',
    gridB: '#51283c',
    deck: '#321a27',
    deckEdge: '#ff8fa8',
    pedestal: '#351c29',
    core: '#e84c73',
    coreEmissive: '#ff6b8b',
    wire: '#ffd1dc',
    glass: '#ff8fa8',
    rings: ['#ff6b8b', '#ff9eb5', '#ff4d6d'],
    sat: '#fff3f6',
    exposure: 1.22,
    bars: ['#54293d', '#c43b62', '#ff6b8b', '#ffd1dc'],
    langFallback: {
      Python: '#ff6b8b',
      'Jupyter Notebook': '#ff9eb5',
      HTML: '#ff4d6d',
      JavaScript: '#f472b6',
      Other: '#c895a6',
    },
  },
  blush: {
    label: 'Blush',
    bg: '#fff0f4',
    fog: '#fff0f4',
    floor: '#ffe4ec',
    gridA: '#f43f5e',
    gridB: '#f7c5d2',
    deck: '#ffdce6',
    deckEdge: '#e11d48',
    pedestal: '#ffe5ec',
    core: '#f43f5e',
    coreEmissive: '#fb7185',
    wire: '#e11d48',
    glass: '#fda4af',
    rings: ['#e11d48', '#f43f5e', '#db2777'],
    sat: '#be123c',
    exposure: 1.05,
    bars: ['#f6ccd8', '#fb7185', '#f43f5e', '#e11d48'],
    langFallback: {
      Python: '#e11d48',
      'Jupyter Notebook': '#f43f5e',
      HTML: '#be123c',
      JavaScript: '#db2777',
      Other: '#9e6b7e',
    },
  },
};

let currentTheme = 'rose';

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

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = THEME_PALETTES[currentTheme].exposure;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(THEME_PALETTES[currentTheme].bg);
scene.fog = new THREE.FogExp2(THEME_PALETTES[currentTheme].fog, 0.0155);

const camera = new THREE.PerspectiveCamera(44, window.innerWidth / window.innerHeight, 0.1, 220);
camera.position.copy(CAM_PRESETS.overview.pos);

const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.maxPolarAngle = Math.PI * 0.49;
controls.minDistance = 4.5;
controls.maxDistance = 42;
controls.target.copy(CAM_PRESETS.overview.target);

// Warm Luminous Rose/Pink Studio Lighting
const hemiLight = new THREE.HemisphereLight('#ffdce6', '#4a2033', 1.15);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight('#fff1f5', 1.85);
keyLight.position.set(16, 22, 18);
scene.add(keyLight);

const pinkRim = new THREE.PointLight('#ff6b8b', 55, 65, 1.5);
pinkRim.position.set(-14, 10, -8);
scene.add(pinkRim);

const coralGlow = new THREE.PointLight('#ff4d6d', 48, 56, 1.5);
coralGlow.position.set(34, 9, 8);
scene.add(coralGlow);

const blushFill = new THREE.PointLight('#ff9eb5', 42, 56, 1.5);
blushFill.position.set(0, 8, 36);
scene.add(blushFill);

// Subtle Rose/Pearl Starfield
const starPalette = ['#ff6b8b', '#ff9eb5', '#ffd1dc', '#f472b6'];
{
  const count = 1400;
  const pos = new Float32Array(count * 3);
  const cols = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    pos[i * 3] = (Math.random() - 0.5) * 180;
    pos[i * 3 + 1] = Math.random() * 68 - 10;
    pos[i * 3 + 2] = (Math.random() - 0.5) * 180;
    const c = new THREE.Color(starPalette[i % starPalette.length]);
    cols[i * 3] = c.r;
    cols[i * 3 + 1] = c.g;
    cols[i * 3 + 2] = c.b;
  }
  const sGeo = new THREE.BufferGeometry();
  sGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  sGeo.setAttribute('color', new THREE.BufferAttribute(cols, 3));
  const sMat = new THREE.PointsMaterial({ size: 0.24, vertexColors: true, transparent: true, opacity: 0.72, depthWrite: false });
  scene.add(new THREE.Points(sGeo, sMat));
}

// Reflective Floor Grid
const floorPlaneMat = new THREE.MeshStandardMaterial({
  color: THEME_PALETTES[currentTheme].floor,
  metalness: 0.58,
  roughness: 0.42,
});
const floorPlane = new THREE.Mesh(new THREE.PlaneGeometry(240, 240), floorPlaneMat);
floorPlane.rotation.x = -Math.PI / 2;
floorPlane.position.y = -2.2;
scene.add(floorPlane);

let floorGrid = new THREE.GridHelper(180, 90, THEME_PALETTES[currentTheme].gridA, THEME_PALETTES[currentTheme].gridB);
floorGrid.position.y = -2.18;
floorGrid.material.transparent = true;
floorGrid.material.opacity = 0.5;
scene.add(floorGrid);

// ==================== ZONE 1: OVERVIEW GLOWING ROSE NEURAL CORE ====================
const coreGroup = new THREE.Group();
coreGroup.position.set(2.4, 0.75, 0);
scene.add(coreGroup);

const innerCoreMat = new THREE.MeshStandardMaterial({
  color: THEME_PALETTES[currentTheme].core,
  emissive: THEME_PALETTES[currentTheme].coreEmissive,
  emissiveIntensity: 0.95,
  metalness: 0.32,
  roughness: 0.18,
  transparent: true,
  opacity: 0.92,
});
const innerCore = new THREE.Mesh(new THREE.IcosahedronGeometry(1.18, 2), innerCoreMat);
coreGroup.add(innerCore);

const wireShellMat = new THREE.MeshBasicMaterial({
  color: THEME_PALETTES[currentTheme].wire,
  wireframe: true,
  transparent: true,
  opacity: 0.34,
});
const wireShell = new THREE.Mesh(new THREE.IcosahedronGeometry(1.62, 2), wireShellMat);
coreGroup.add(wireShell);

const glassShellMat = new THREE.MeshPhysicalMaterial({
  color: THEME_PALETTES[currentTheme].glass,
  roughness: 0.14,
  metalness: 0.08,
  transmission: 0.72,
  transparent: true,
  opacity: 0.32,
  thickness: 0.85,
});
const glassShell = new THREE.Mesh(new THREE.SphereGeometry(1.88, 36, 36), glassShellMat);
coreGroup.add(glassShell);

const orbitRings = [];
const orbitMats = [];
const satMats = [];
const ringSpecs = [
  { r: 2.55, tube: 0.036, tilt: [Math.PI * 0.42, 0.22, 0] },
  { r: 2.95, tube: 0.028, tilt: [-Math.PI * 0.36, 0.48, 0.2] },
  { r: 3.35, tube: 0.022, tilt: [Math.PI * 0.28, -0.4, 0.3] },
];
ringSpecs.forEach((spec, idx) => {
  const col = THEME_PALETTES[currentTheme].rings[idx];
  const pivot = new THREE.Group();
  pivot.rotation.set(spec.tilt[0], spec.tilt[1], spec.tilt[2]);
  const rMat = new THREE.MeshStandardMaterial({
    color: col,
    emissive: col,
    emissiveIntensity: 0.75,
    metalness: 0.62,
    roughness: 0.22,
  });
  pivot.add(new THREE.Mesh(new THREE.TorusGeometry(spec.r, spec.tube, 16, 110), rMat));
  const sMat = new THREE.MeshBasicMaterial({ color: THEME_PALETTES[currentTheme].sat });
  const sat = new THREE.Mesh(new THREE.SphereGeometry(0.115, 16, 16), sMat);
  sat.position.set(spec.r, 0, 0);
  pivot.add(sat);
  coreGroup.add(pivot);
  orbitRings.push(pivot);
  orbitMats.push(rMat);
  satMats.push(sMat);
});

// ==================== ZONE 2: INTERACTIVE 3D CONTRIBUTION CITY ====================
const cityGroup = new THREE.Group();
cityGroup.position.copy(ZONES.city);
scene.add(cityGroup);

const cityDeckMat = new THREE.MeshStandardMaterial({
  color: THEME_PALETTES[currentTheme].deck,
  metalness: 0.55,
  roughness: 0.38,
});
const cityDeck = new THREE.Mesh(new THREE.BoxGeometry(20.6, 0.36, 7.6), cityDeckMat);
cityDeck.position.y = -0.18;
cityGroup.add(cityDeck);

const deckEdgeMat = new THREE.LineBasicMaterial({
  color: THEME_PALETTES[currentTheme].deckEdge,
  transparent: true,
  opacity: 0.55,
});
const deckEdge = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(20.65, 0.38, 7.65)), deckEdgeMat);
deckEdge.position.y = -0.18;
cityGroup.add(deckEdge);

const cityBars = [];
const barGeo = new THREE.BoxGeometry(0.6, 1, 0.6);

function colorForRatio(r) {
  const pal = THEME_PALETTES[currentTheme].bars;
  if (r <= 0.001) return new THREE.Color(pal[0]);
  if (r < 0.3) return new THREE.Color(pal[1]);
  if (r < 0.6) return new THREE.Color(pal[2]);
  return new THREE.Color(pal[3]);
}

function buildContributionCity(weeks) {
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
        emissiveIntensity: cnt === 0 ? 0.06 : 0.34 + ratio * 0.5,
        metalness: 0.38,
        roughness: 0.25,
      });
      const mesh = new THREE.Mesh(barGeo, mat);
      mesh.position.set(startX + c * stepX, targetH / 2, startZ + r * stepZ);
      mesh.scale.set(1, 0.01, 1);
      mesh.userData = {
        kind: 'cityBar',
        date: dayObj.date,
        count: cnt,
        ratio,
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
const pedestalMats = [];

function createSculpture(kind, hex) {
  const g = new THREE.Group();
  const c = new THREE.Color(hex);
  const matSolid = new THREE.MeshStandardMaterial({
    color: c,
    emissive: c,
    emissiveIntensity: 0.36,
    metalness: 0.45,
    roughness: 0.22,
    transparent: true,
    opacity: 0.88,
  });
  const matWire = new THREE.MeshBasicMaterial({ color: c, wireframe: true, transparent: true, opacity: 0.62 });

  const baseMat = new THREE.MeshStandardMaterial({
    color: THEME_PALETTES[currentTheme].pedestal,
    metalness: 0.55,
    roughness: 0.36,
  });
  pedestalMats.push(baseMat);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(1.72, 1.92, 0.24, 32), baseMat);
  base.position.y = -0.12;
  g.add(base);

  const rimMat = new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.78 });
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1.72, 0.032, 12, 64), rimMat);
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
    hero.add(
      new THREE.Mesh(
        new THREE.CylinderGeometry(0.08, 0.08, 2.5, 16),
        new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.6 })
      )
    );
  } else if (kind === 'box') {
    const road = new THREE.Mesh(
      new THREE.BoxGeometry(2.3, 0.16, 1.5),
      new THREE.MeshStandardMaterial({ color: '#452336', metalness: 0.5, roughness: 0.42 })
    );
    road.position.y = -0.65;
    hero.add(road);
    const bbox = new THREE.Mesh(new THREE.BoxGeometry(1.25, 1.1, 1.05), matWire);
    bbox.position.set(-0.25, -0.05, 0);
    hero.add(bbox);
    const dash = new THREE.Mesh(new THREE.BoxGeometry(0.75, 1.25, 0.16), matSolid);
    dash.position.set(0.72, 0.1, -0.2);
    hero.add(dash);
  } else if (kind === 'hub') {
    hero.add(new THREE.Mesh(new THREE.OctahedronGeometry(0.72, 0), matSolid));
    const ring = new THREE.Mesh(new THREE.TorusGeometry(1.32, 0.028, 12, 64), matWire);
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
  g.userData.rimMat = rimMat;
  return g;
}

for (const proj of PROJECTS) {
  const sc = createSculpture(proj.sculpture, proj.color);
  sc.position.set(proj.localPos[0], proj.localPos[1], proj.localPos[2]);
  projectsGroup.add(sc);
  projectSculptures.push({ proj, group: sc });

  const hit = new THREE.Mesh(
    new THREE.CylinderGeometry(1.9, 1.9, 3.6, 16),
    new THREE.MeshBasicMaterial({ visible: false })
  );
  hit.position.set(proj.localPos[0], 1.5, proj.localPos[2]);
  hit.userData = { kind: 'project', proj, sculpture: sc };
  projectsGroup.add(hit);
  projectHitboxes.push(hit);
}

{
  const pts = PROJECTS.map((p) => new THREE.Vector3(p.localPos[0], 0.05, p.localPos[2]));
  const curve = new THREE.CatmullRomCurve3(pts);
  projectsGroup.add(
    new THREE.Line(
      new THREE.BufferGeometry().setFromPoints(curve.getPoints(80)),
      new THREE.LineBasicMaterial({ color: '#ff8fa8', transparent: true, opacity: 0.45 })
    )
  );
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
    { name: 'Python', pct: 52.9, color: '#ff6b8b' },
    { name: 'Jupyter Notebook', pct: 23.9, color: '#ff9eb5' },
    { name: 'HTML', pct: 15.1, color: '#ff4d6d' },
    { name: 'JavaScript', pct: 5.2, color: '#f472b6' },
  ];

  list.forEach((lg, i) => {
    const r = 3.2 - i * 0.52;
    const pct = lg.pct == null ? Math.max(12, 65 - i * 14) : lg.pct;
    const arc = Math.max(0.28, Math.min(Math.PI * 1.92, (pct / 100) * Math.PI * 2));
    const colHex = THEME_PALETTES[currentTheme].langFallback[lg.name] || lg.color || '#ff6b8b';
    const col = new THREE.Color(colHex);
    const mat = new THREE.MeshStandardMaterial({
      color: col,
      emissive: col,
      emissiveIntensity: 0.52,
      metalness: 0.52,
      roughness: 0.22,
      transparent: true,
      opacity: 0.94,
    });
    const mesh = new THREE.Mesh(new THREE.TorusGeometry(r, 0.14, 18, 96, arc), mat);
    mesh.rotation.x = Math.PI * 0.34;
    mesh.rotation.z = i * 0.4;
    mesh.userData = { kind: 'langRing', lang: lg };
    langGroup.add(mesh);
    langMeshes.push({ lang: lg, mesh, baseEmissive: 0.52 });
  });
}

// ==================== THEME SWITCHER (ROSE ↔ BLUSH) ====================
let githubData = null;

function applyTheme(themeKey) {
  currentTheme = themeKey;
  const pal = THEME_PALETTES[themeKey];
  document.body.classList.toggle('theme-blush', themeKey === 'blush');
  document.getElementById('theme-label').textContent = pal.label;

  renderer.toneMappingExposure = pal.exposure;
  scene.background = new THREE.Color(pal.bg);
  scene.fog.color.set(pal.fog);
  floorPlaneMat.color.set(pal.floor);

  scene.remove(floorGrid);
  floorGrid = new THREE.GridHelper(180, 90, pal.gridA, pal.gridB);
  floorGrid.position.y = -2.18;
  floorGrid.material.transparent = true;
  floorGrid.material.opacity = themeKey === 'blush' ? 0.6 : 0.48;
  scene.add(floorGrid);

  innerCoreMat.color.set(pal.core);
  innerCoreMat.emissive.set(pal.coreEmissive);
  wireShellMat.color.set(pal.wire);
  glassShellMat.color.set(pal.glass);
  orbitMats.forEach((m, i) => {
    m.color.set(pal.rings[i]);
    m.emissive.set(pal.rings[i]);
  });
  satMats.forEach((m) => m.color.set(pal.sat));

  cityDeckMat.color.set(pal.deck);
  deckEdgeMat.color.set(pal.deckEdge);
  pedestalMats.forEach((m) => m.color.set(pal.pedestal));

  for (const bar of cityBars) {
    const col = colorForRatio(bar.userData.ratio);
    bar.material.color.copy(col);
    bar.material.emissive.copy(col);
  }

  for (const item of langMeshes) {
    const colHex = pal.langFallback[item.lang.name] || item.lang.color || pal.rings[0];
    item.mesh.material.color.set(colHex);
    item.mesh.material.emissive.set(colHex);
  }
  populateLanguageList(githubData?.languages);
}

document.getElementById('theme-toggle').addEventListener('click', () => {
  applyTheme(currentTheme === 'rose' ? 'blush' : 'rose');
});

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
function openProject(proj) {
  setView('projects');
  const worldPos = new THREE.Vector3(
    ZONES.projects.x + proj.localPos[0],
    1.55,
    ZONES.projects.z + proj.localPos[2]
  );
  glideCamera(
    new THREE.Vector3(worldPos.x - 1.2, 3.8, worldPos.z + 6.4),
    new THREE.Vector3(worldPos.x + 1.0, 1.5, worldPos.z),
    0.95
  );

  document.querySelectorAll('.p-pill').forEach((el) => el.classList.toggle('active', el.dataset.id === proj.id));

  const liveRepo = githubData?.repos?.[proj.id];
  document.getElementById('d-num').textContent = proj.num;
  document.getElementById('d-num').style.color = proj.color;
  document.getElementById('d-title').textContent = proj.title;
  document.getElementById('d-desc').textContent = proj.desc;
  document.getElementById('d-flow').textContent = proj.flow;

  document.getElementById('d-tags').innerHTML = proj.tags.map((t) => `<span class="d-tag">${t}</span>`).join('');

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
    item.mesh.material.emissiveIntensity = isHit && activeLangName ? 1.05 : item.baseEmissive;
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
  const pal = THEME_PALETTES[currentTheme].langFallback;
  const src = langs && langs.length ? langs.slice(0, 5) : [
    { name: 'Python', pct: null },
    { name: 'Jupyter Notebook', pct: null },
    { name: 'HTML', pct: null },
    { name: 'JavaScript', pct: null },
  ];
  for (const lg of src) {
    const btn = document.createElement('button');
    btn.className = 'lang-row';
    btn.dataset.lang = lg.name;
    btn.classList.toggle('active', activeLangName === lg.name);
    const colHex = pal[lg.name] || lg.color || '#ff6b8b';
    btn.style.setProperty('--lc', colHex);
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
let hoveredSculpture = null;
let pointerClient = { x: 0, y: 0 };
let tiltTarget = { x: 0, y: 0 };
let tiltCur = { x: 0, y: 0 };
const tiltCard = document.querySelector('.tilt-card');

window.addEventListener('pointermove', (e) => {
  pointer.x = (e.clientX / window.innerWidth) * 2 - 1;
  pointer.y = -(e.clientY / window.innerHeight) * 2 + 1;
  pointerClient.x = e.clientX;
  pointerClient.y = e.clientY;
  tiltTarget.x = -pointer.y * 3.0;
  tiltTarget.y = pointer.x * 3.4;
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

  if (transition) {
    transition.t += dt / transition.dur;
    const p = Math.min(1, transition.t);
    const ease = 1 - Math.pow(1 - p, 3);
    camera.position.lerpVectors(transition.startPos, transition.endPos, ease);
    controls.target.lerpVectors(transition.startTarget, transition.endTarget, ease);
    if (p >= 1) transition = null;
  }

  controls.update();

  if (!reducedMotion) {
    innerCore.rotation.y = t * 0.22;
    wireShell.rotation.y = -t * 0.14;
    wireShell.rotation.x = t * 0.08;
    orbitRings[0].rotation.z = t * 0.26;
    orbitRings[1].rotation.z = -t * 0.19;
    orbitRings[2].rotation.z = t * 0.15;

    for (let i = 0; i < projectSculptures.length; i++) {
      projectSculptures[i].group.userData.hero.rotation.y = t * 0.24 + i * 0.8;
    }

    for (let i = 0; i < langMeshes.length; i++) {
      langMeshes[i].mesh.rotation.z += dt * (i % 2 === 0 ? 0.12 : -0.1);
    }

    for (const bar of cityBars) {
      const targetScale = bar.userData.targetH;
      if (Math.abs(bar.scale.y - targetScale) > 0.005 && t > bar.userData.delay) {
        bar.scale.y += (targetScale - bar.scale.y) * Math.min(1, dt * 4.5);
        bar.position.y = bar.scale.y / 2;
      }
    }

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

  // Interactive Hover Tooltips across City, Projects, and Languages
  raycaster.setFromCamera(pointer, camera);
  if (hoveredBar) {
    hoveredBar.material.emissiveIntensity = hoveredBar.userData.baseEmissive;
    hoveredBar = null;
  }
  if (hoveredSculpture) {
    hoveredSculpture.userData.rimMat.opacity = 0.78;
    hoveredSculpture = null;
  }

  const cityHits = currentView === 'city' ? raycaster.intersectObjects(cityBars, false) : [];
  const pHits = currentView === 'projects' ? raycaster.intersectObjects(projectHitboxes, false) : [];
  const lHits = currentView === 'languages' ? raycaster.intersectObjects(langMeshes.map((m) => m.mesh), false) : [];

  if (cityHits.length) {
    hoveredBar = cityHits[0].object;
    hoveredBar.material.emissiveIntensity = 1.4;
    const { date, count } = hoveredBar.userData;
    tooltipEl.textContent = `${date}  ·  ${count} ${count === 1 ? 'commit' : 'commits'}`;
    tooltipEl.style.left = `${pointerClient.x + 14}px`;
    tooltipEl.style.top = `${pointerClient.y - 34}px`;
    tooltipEl.classList.remove('hidden');
    canvas.style.cursor = 'pointer';
  } else if (pHits.length) {
    const { proj, sculpture } = pHits[0].object.userData;
    hoveredSculpture = sculpture;
    sculpture.userData.rimMat.opacity = 1;
    tooltipEl.textContent = `${proj.title}  ·  click to inspect`;
    tooltipEl.style.left = `${pointerClient.x + 14}px`;
    tooltipEl.style.top = `${pointerClient.y - 34}px`;
    tooltipEl.classList.remove('hidden');
    canvas.style.cursor = 'pointer';
  } else if (lHits.length) {
    const lg = lHits[0].object.userData.lang;
    const disp = lg.name === 'Jupyter Notebook' ? 'Jupyter' : lg.name;
    const pct = lg.pct != null ? `${lg.pct.toFixed(1)}%` : '—';
    tooltipEl.textContent = `${disp}  ·  ${pct}  (click to highlight)`;
    tooltipEl.style.left = `${pointerClient.x + 14}px`;
    tooltipEl.style.top = `${pointerClient.y - 34}px`;
    tooltipEl.classList.remove('hidden');
    canvas.style.cursor = 'pointer';
  } else {
    tooltipEl.classList.add('hidden');
    canvas.style.cursor = 'grab';
  }

  renderer.render(scene, camera);
}

animate();
