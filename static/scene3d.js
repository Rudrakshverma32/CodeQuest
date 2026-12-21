import * as THREE from '/vendor/three.module.min.js';

// CodeQuest — 60 FPS 3D Floating Liquid Glass Environment
// Palette: Deep Ocean (#243B4A), Smoky Slate (#4E4D5C), Ice Crystal (#87BCDE).

function startScene() {
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  const canvas = document.querySelector('#cq-3d-bg');
  if (!canvas) return;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas, antialias: true, alpha: true, powerPreference: 'default', stencil: false, depth: true,
    });
  } catch {
    return;
  }

  const reducedMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches || false;
  const isLowTier = (navigator.hardwareConcurrency || 8) <= 4 || window.innerWidth < 900;
  const dprCap = isLowTier ? 1 : 1.5;

  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, dprCap));
  renderer.setSize(window.innerWidth, window.innerHeight, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.16;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  document.documentElement.classList.add('has-webgl-3d');

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.1, 100);
  camera.position.set(0, 0, 14.2);

  const rig = new THREE.Group();
  scene.add(rig);

  // Studio PMREM environment map tuned exclusively to Deep Ocean / Smoky Slate / Ice Crystal
  const pmrem = new THREE.PMREMGenerator(renderer);
  let envRT = null;
  function buildEnvMap() {
    const envScene = new THREE.Scene();
    envScene.background = new THREE.Color('#162530');
    const panelGeo = new THREE.PlaneGeometry(1, 1);
    const addPanel = (color, intensity, pos, scale) => {
      const m = new THREE.Mesh(
        panelGeo,
        new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(intensity), side: THREE.DoubleSide })
      );
      m.position.set(...pos);
      m.scale.set(...scale);
      m.lookAt(0, 0, 0);
      envScene.add(m);
    };
    addPanel('#eef5fa', 3.2, [0, 9, 4], [16, 4.5, 1]);
    addPanel('#87bcde', 3.8, [-10, 4, 4], [12, 7, 1]);
    addPanel('#b8dcf3', 3.4, [10, 6, 4], [10, 6, 1]);
    addPanel('#4e4d5c', 2.4, [10, -3, 3], [12, 7, 1]);
    addPanel('#5f9ec6', 2.8, [-9, -6, 4], [10, 6, 1]);
    addPanel('#243b4a', 1.8, [0, -9, 3], [14, 5, 1]);
    if (envRT) envRT.dispose();
    envRT = pmrem.fromScene(envScene, 0.04);
    scene.environment = envRT.texture;
  }

  // Cool ocean-crystal lighting rig
  const ambLight = new THREE.AmbientLight('#b8d4e6', 0.55);
  scene.add(ambLight);
  const keyLight = new THREE.DirectionalLight('#f2f8fc', 2.4);
  keyLight.position.set(7, 8, 10);
  scene.add(keyLight);
  const iceLightA = new THREE.PointLight('#87bcde', 30, 40, 1.4);
  iceLightA.position.set(-8.5, 4.8, 6.5);
  scene.add(iceLightA);
  const slateLight = new THREE.PointLight('#6a7c96', 24, 36, 1.4);
  slateLight.position.set(8.5, -4.2, 6);
  scene.add(slateLight);
  const iceLightB = new THREE.PointLight('#b8dcf3', 26, 36, 1.4);
  iceLightB.position.set(6.5, 5.6, 6.5);
  scene.add(iceLightB);

  // Single-pass smoked-slate & ice-crystal liquid-glass material
  const glassMaterials = [];
  function makeGlassMaterial(tint, opacity = 0.34, roughness = 0.05) {
    const mat = new THREE.MeshPhysicalMaterial({
      color: new THREE.Color(tint),
      metalness: 0.16,
      roughness,
      transparent: true,
      opacity,
      ior: 1.52,
      reflectivity: 1.0,
      iridescence: 0.55,
      iridescenceIOR: 1.32,
      iridescenceThicknessRange: [120, 320],
      clearcoat: 1.0,
      clearcoatRoughness: 0.025,
      envMapIntensity: 1.85,
      specularIntensity: 1.0,
      specularColor: new THREE.Color('#eef6fc'),
      depthWrite: false,
      side: THREE.FrontSide,
    });
    glassMaterials.push(mat);
    return mat;
  }

  // Custom GLSL Ice Crystal Fresnel rim shader
  const fresnelUniforms = {
    uTime: { value: 0 },
    uOpacity: { value: 0.85 },
  };
  const fresnelMat = new THREE.ShaderMaterial({
    uniforms: fresnelUniforms,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    vertexShader: `
      varying vec3 vNormalW;
      varying vec3 vViewDir;
      void main() {
        vec4 worldPos = modelMatrix * vec4(position, 1.0);
        vNormalW = normalize(mat3(modelMatrix) * normal);
        vViewDir = normalize(cameraPosition - worldPos.xyz);
        gl_Position = projectionMatrix * viewMatrix * worldPos;
      }
    `,
    fragmentShader: `
      uniform float uTime;
      uniform float uOpacity;
      varying vec3 vNormalW;
      varying vec3 vViewDir;
      vec3 icePalette(float t) {
        vec3 deepOcean  = vec3(0.141, 0.231, 0.290); // #243B4A
        vec3 cyanGlint  = vec3(0.408, 0.831, 0.973); // electric cyan refraction
        vec3 iceCrystal = vec3(0.529, 0.737, 0.871); // #87BCDE
        vec3 violetRim  = vec3(0.643, 0.573, 0.910); // subtle chromatic violet
        vec3 iceBright  = vec3(0.92, 0.97, 1.00);    // specular frost
        float p = fract(t) * 5.0;
        if (p < 1.0) return mix(iceCrystal, cyanGlint, p);
        if (p < 2.0) return mix(cyanGlint, iceBright, p - 1.0);
        if (p < 3.0) return mix(iceBright, violetRim, p - 2.0);
        if (p < 4.0) return mix(violetRim, iceCrystal, p - 3.0);
        return mix(iceCrystal, mix(deepOcean, iceBright, 0.70), p - 4.0);
      }
      void main() {
        float ndotv = abs(dot(normalize(vNormalW), normalize(vViewDir)));
        float fres = pow(1.0 - ndotv, 2.3);
        float shift = dot(vNormalW, vec3(0.35, 0.65, 0.2)) * 0.42 + uTime * 0.05;
        vec3 col = icePalette(shift);
        float alpha = fres * uOpacity;
        gl_FragColor = vec4(col, alpha);
      }
    `,
  });

  const wireMat = new THREE.LineBasicMaterial({ color: '#87bcde', transparent: true, opacity: 0.30 });

  function makeGlassObject(geo, tint, opacity, addFresnel = true, addWire = false) {
    const group = new THREE.Group();
    group.add(new THREE.Mesh(geo, makeGlassMaterial(tint, opacity)));
    if (addFresnel) {
      const rim = new THREE.Mesh(geo, fresnelMat);
      rim.scale.setScalar(1.004);
      group.add(rim);
    }
    if (addWire) group.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo), wireMat));
    return group;
  }

  const sculptures = [];
  function addSculpture(obj, basePos, floatAmp, floatSpeed, rotSpeed, phase) {
    obj.position.set(...basePos);
    rig.add(obj);
    sculptures.push({ obj, base: new THREE.Vector3(...basePos), floatAmp, floatSpeed, rotSpeed, phase });
  }

  // 1. Torus Ring
  const torus = makeGlassObject(new THREE.TorusGeometry(2.15, 0.50, isLowTier ? 18 : 32, isLowTier ? 44 : 84), '#87bcde', 0.32, true, false);
  torus.rotation.set(0.68, -0.45, 0.3);
  addSculpture(torus, [8.2, 3.2, -1.6], 0.38, 0.42, [0.06, 0.09, 0.03], 0.4);

  // 2. Faceted Crystal
  const crystalGeo = new THREE.OctahedronGeometry(1.5, 0);
  crystalGeo.scale(0.84, 1.55, 0.84);
  addSculpture(makeGlassObject(crystalGeo, '#b8dcf3', 0.34, true, true), [-8.1, 3.6, -2.0], 0.44, 0.36, [0.05, 0.12, -0.04], 1.7);

  // 3. Liquid Glass Ribbon
  const curvePts = [];
  for (let i = 0; i < 64; i++) {
    const a = (i / 64) * Math.PI * 2;
    const r = 1.85 + 0.48 * Math.sin(3 * a);
    curvePts.push(new THREE.Vector3(Math.cos(a) * r, Math.sin(a) * r * 0.68, Math.sin(2 * a) * 0.72));
  }
  const ribbonGeo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(curvePts, true), isLowTier ? 56 : 108, 0.25, isLowTier ? 12 : 18, true);
  addSculpture(makeGlassObject(ribbonGeo, '#6a96b3', 0.36, true, false), [-7.8, -3.5, -2.4], 0.4, 0.33, [0.04, -0.08, 0.05], 2.9);

  // 4. Translucent Glass Sphere
  addSculpture(makeGlassObject(new THREE.SphereGeometry(1.22, isLowTier ? 24 : 40, isLowTier ? 24 : 40), '#d3e9f7', 0.30, true, false), [8.9, -1.1, -0.8], 0.36, 0.48, [0.02, 0.05, 0.02], 0.9);

  // 5. Nested Geometric Core
  const icoGroup = new THREE.Group();
  icoGroup.add(makeGlassObject(new THREE.IcosahedronGeometry(1.42, 0), '#4e4d5c', 0.36, true, true));
  icoGroup.add(makeGlassObject(new THREE.BoxGeometry(0.88, 0.88, 0.88), '#87bcde', 0.42, true, false));
  addSculpture(icoGroup, [7.2, -4.1, -2.2], 0.42, 0.31, [-0.04, 0.09, 0.03], 4.1);

  // 6. Floating Prisms
  [
    { geo: new THREE.TetrahedronGeometry(0.64), pos: [-2.9, 5.2, -3.4], tint: '#87bcde', amp: 0.3, spd: 0.5, rot: [0.09, -0.06, 0.07], ph: 1.1 },
    { geo: new THREE.CylinderGeometry(0.45, 0.45, 0.96, 6), pos: [3.4, -5.0, -3.0], tint: '#b8dcf3', amp: 0.32, spd: 0.44, rot: [-0.07, 0.08, 0.05], ph: 2.3 },
    { geo: new THREE.OctahedronGeometry(0.52), pos: [2.5, 5.3, -3.8], tint: '#63687b', amp: 0.28, spd: 0.56, rot: [0.06, 0.1, -0.05], ph: 3.7 },
  ].forEach(s => addSculpture(makeGlassObject(s.geo, s.tint, 0.34, true, true), s.pos, s.amp, s.spd, s.rot, s.ph));

  // 7. Instanced Micro Crystal Motes
  const moteCount = isLowTier ? 16 : 32;
  const moteMat = new THREE.MeshPhysicalMaterial({
    color: '#87bcde', roughness: 0.08, metalness: 0.25, transparent: true, opacity: 0.58, envMapIntensity: 1.6, depthWrite: false,
  });
  const motes = new THREE.InstancedMesh(new THREE.OctahedronGeometry(0.09, 0), moteMat, moteCount);
  const moteData = [];
  const dummy = new THREE.Object3D();
  for (let i = 0; i < moteCount; i++) {
    const a = (i / moteCount) * Math.PI * 2 + (i % 3) * 0.4;
    const rad = 5.2 + (i % 5) * 1.25;
    moteData.push({ x: Math.cos(a) * rad * 1.28, y: Math.sin(a) * rad * 0.72, z: -1.0 - (i % 4) * 1.6, scale: 0.65 + (i % 4) * 0.34, phase: i * 0.73, speed: 0.24 + (i % 5) * 0.06 });
  }
  rig.add(motes);

  // Single icy Liquid Glass theme
  buildEnvMap();
  renderer.toneMappingExposure = 1.18;
  ambLight.color.set('#9ab8cc'); ambLight.intensity = 0.54;
  keyLight.color.set('#f2f8fc'); keyLight.intensity = 2.4;
  iceLightA.intensity = 30; slateLight.intensity = 24; iceLightB.intensity = 26;
  wireMat.color.set('#87bcde'); wireMat.opacity = 0.30;
  moteMat.opacity = 0.62; moteMat.color.set('#b8dcf3');
  glassMaterials.forEach(m => { m.opacity = 0.34; m.envMapIntensity = 1.9; });
  if (reducedMotion) renderer.render(scene, camera);

  let targetX = 0, targetY = 0, curX = 0, curY = 0;
  window.addEventListener('pointermove', ev => {
    if (reducedMotion || ev.pointerType === 'touch') return;
    targetX = ((ev.clientX / window.innerWidth) - 0.5) * 1.25;
    targetY = ((ev.clientY / window.innerHeight) - 0.5) * -0.82;
  }, { passive: true });

  window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, dprCap));
    renderer.setSize(window.innerWidth, window.innerHeight, false);
    if (reducedMotion) renderer.render(scene, camera);
  }, { passive: true });

  let rafId = null;
  const startTime = performance.now();
  let lastFrame = startTime;

  function renderFrame(now) {
    rafId = null;
    if (document.hidden) return;
    const t = (now - startTime) * 0.001;
    const dt = Math.min((now - lastFrame) * 0.001, 0.05);
    lastFrame = now;

    fresnelUniforms.uTime.value = t;
    curX += (targetX - curX) * Math.min(dt * 3.0, 1);
    curY += (targetY - curY) * Math.min(dt * 3.0, 1);
    camera.position.x = curX;
    camera.position.y = curY;
    camera.lookAt(0, 0, -1.5);

    iceLightA.position.x = -8.5 + Math.sin(t * 0.22) * 2.4;
    iceLightA.position.y = 4.8 + Math.cos(t * 0.18) * 1.5;
    slateLight.position.x = 8.5 + Math.cos(t * 0.20) * 2.2;
    iceLightB.position.y = 5.6 + Math.sin(t * 0.25) * 1.6;

    for (let i = 0; i < sculptures.length; i++) {
      const s = sculptures[i];
      s.obj.position.y = s.base.y + Math.sin(t * s.floatSpeed + s.phase) * s.floatAmp;
      s.obj.position.x = s.base.x + Math.cos(t * s.floatSpeed * 0.6 + s.phase) * (s.floatAmp * 0.35);
      s.obj.rotation.x += s.rotSpeed[0] * dt;
      s.obj.rotation.y += s.rotSpeed[1] * dt;
      s.obj.rotation.z += s.rotSpeed[2] * dt;
    }

    for (let i = 0; i < moteCount; i++) {
      const md = moteData[i];
      dummy.position.set(md.x + Math.cos(t * md.speed + md.phase) * 0.28, md.y + Math.sin(t * md.speed * 1.1 + md.phase) * 0.34, md.z);
      dummy.rotation.set(t * 0.26 + md.phase, t * 0.18 + md.phase, 0);
      dummy.scale.setScalar(md.scale);
      dummy.updateMatrix();
      motes.setMatrixAt(i, dummy.matrix);
    }
    motes.instanceMatrix.needsUpdate = true;

    renderer.render(scene, camera);
    if (!reducedMotion) rafId = requestAnimationFrame(renderFrame);
  }

  document.addEventListener('visibilitychange', () => {
    if (document.hidden && rafId !== null) { cancelAnimationFrame(rafId); rafId = null; }
    else if (!document.hidden && !reducedMotion && rafId === null) { lastFrame = performance.now(); rafId = requestAnimationFrame(renderFrame); }
  });

  canvas.addEventListener('webglcontextlost', ev => {
    ev.preventDefault();
    if (rafId !== null) { cancelAnimationFrame(rafId); rafId = null; }
    document.documentElement.classList.remove('has-webgl-3d');
  });

  renderer.render(scene, camera);
  if (!reducedMotion) rafId = requestAnimationFrame(renderFrame);
}

if (document.readyState === 'complete') setTimeout(startScene, 80);
else window.addEventListener('load', () => setTimeout(startScene, 80), { once: true });
