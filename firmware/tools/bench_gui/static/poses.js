// poses.js – Skizzen der Platine rev B1 für die geführten Kalibrierungen (cal acc, cal axes, cal mag).
//
// Die Platine ist ein Quader mit den Teilen, an denen man sie erkennt: Teensy mit USB-Stecker, Funkmodul,
// Summer und Servostecker. Lagen aus hardware/mainboard/kicad/mainboard.kicad_pcb (Umriss 54 × 120 mm,
// Mitte bei KiCad x 127 / y 110). Platinenkoordinaten in mm:
//   X quer, + zur Seite mit Summer und J_STACK (− Funkmodul E22)
//   Y längs, + zur Spitze (Teensy-USB, GPS, J_STACK), − zu den Servosteckern YAW/PITCH
//   Z senkrecht, + aus der Bestückseite
// Das sind auch die Pfeile im Bestückungsdruck neben der IMU (X, Y, Z+). Jede Lage legt fest, wohin X, Y
// und Z in der Welt zeigen (z nach oben); gezeichnet wird mit festem Blick von vorn rechts oben.

const POSE_BOARD = { x: 27, y: 60, t: 1.2 };          // halbe Breite, halbe Länge, halbe Dicke
const POSE_PARTS = [                                 // Grundriss (X, Y), Höhe über der Bestückseite, Farbe
  { name: 'Teensy', poly: rect(-9, 9, -30, 31), z: [0, 9], color: '#24402f' },
  { name: 'USB', poly: rect(-4, 4, 27.5, 32), z: [9, 12], color: '#c4c7cc' },
  { name: 'Kabel', poly: rect(-2, 2, 32, 46), z: [9.5, 11.5], color: '#3a3a3a' },
  { name: 'Funkmodul', poly: rect(-25.5, -9.5, -11, 15), z: [0, 3.5], color: '#c9ccd1' },
  { name: 'Summer', poly: circle(12.1, 30.7, 6, 10), z: [0, 9.5], color: '#1c1c1c' },
  { name: 'J5', poly: rect(-19.4, -9.4, -55, -46), z: [0, 7], color: '#ecebe6' },
  { name: 'J6', poly: rect(-7.8, 2.2, -55, -46), z: [0, 7], color: '#ecebe6' },
];
const POSE_BOARD_COLOR = '#2f6b45';

function rect(x0, x1, y0, y1) { return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]; }
function circle(cx, cy, r, n) { return Array.from({ length: n }, (_, i) => [cx + r * Math.cos(2 * Math.PI * i / n), cy + r * Math.sin(2 * Math.PI * i / n)]); }

// Lagen: Weltrichtung von Platinen-X, -Y, -Z (Welt: x rechts, y nach hinten, z oben)
const POSES = {
  oben:      { X: [0, -1, 0], Y: [1, 0, 0], Z: [0, 0, 1] },
  unten:     { X: [0, 1, 0], Y: [1, 0, 0], Z: [0, 0, -1] },
  funk:      { X: [0, 0, 1], Y: [-1, 0, 0], Z: [0, -1, 0] },    // Kante mit dem Funkmodul unten
  summer:    { X: [0, 0, -1], Y: [1, 0, 0], Z: [0, -1, 0] },    // Kante mit Summer/J_STACK unten
  spitzeab:  { X: [-1, 0, 0], Y: [0, 0, -1], Z: [0, -1, 0] },   // Spitze unten
  spitzeauf: { X: [1, 0, 0], Y: [0, 0, 1], Z: [0, -1, 0] },     // Spitze oben
};

// Text unter dem Bild; Reihenfolge wie in Calib.cpp (calAcc, POS[])
const ACC_POSES = [
  ['oben', 'Flach hinlegen, Bestückseite (Teensy) nach oben.'],
  ['unten', 'Umdrehen: flach, Bestückseite nach unten.'],
  ['funk', 'Hochkant auf die lange Kante mit dem Funkmodul (E22) stellen. Die Bestückseite zeigt zur Seite.'],
  ['summer', 'Hochkant auf die andere lange Kante stellen, die mit Summer und J_STACK.'],
  ['spitzeab', 'Senkrecht, Spitze nach unten: das Ende mit Teensy-USB und GPS unten, die Servostecker oben. In der Hand halten, das USB-Kabel nicht knicken.'],
  ['spitzeauf', 'Senkrecht, Spitze nach oben: die Servostecker (YAW, PITCH) unten, Teensy-USB oben.'],
];

const POSE_EYE = norm([0.55, -1, 0.75]);             // Blickrichtung zur Kamera
const POSE_RIGHT = norm(cross([0, 0, 1], POSE_EYE));
const POSE_UP = cross(POSE_EYE, POSE_RIGHT);

function norm(v) { const l = Math.hypot(...v); return v.map((x) => x / l); }
function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

// Platinenpunkt -> Welt
function poseWorld(pose, p) { return [0, 1, 2].map((i) => pose.X[i] * p[0] + pose.Y[i] * p[1] + pose.Z[i] * p[2]); }
function proj(w) { return { x: dot(w, POSE_RIGHT), y: -dot(w, POSE_UP), c: dot(w, POSE_EYE) }; }

// Prisma aus Grundriss und Höhe -> Flächen in Weltkoordinaten
function prism(pose, poly, z0, z1, color) {
  const bot = poly.map(([x, y]) => poseWorld(pose, [x, y, z0])), top = poly.map(([x, y]) => poseWorld(pose, [x, y, z1]));
  const n = poly.length, faces = [{ pts: bot.slice().reverse(), color }, { pts: top, color }];
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; faces.push({ pts: [bot[i], bot[j], top[j], top[i]], color }); }
  return faces;
}

// sichtbare Flächen eines Körpers, mit Schattierung; der Körper ist konvex, also genügt die Rückseitenprüfung
function shadeFaces(faces) {
  const light = norm([0.3, -0.45, 1]), out = [];
  for (const f of faces) {
    const [a, b, c] = f.pts, n = norm(cross(b.map((v, i) => v - a[i]), c.map((v, i) => v - a[i])));
    if (dot(n, POSE_EYE) <= 1e-6) continue;
    const sh = 0.55 + 0.45 * Math.max(0, dot(n, light));
    out.push({ pts: f.pts.map(proj), fill: `color-mix(in srgb, ${f.color} ${Math.round(sh * 100)}%, #000)` });
  }
  return out;
}

function poseSvgParts(pose) {
  const B = POSE_BOARD, all = [];
  const board = shadeFaces(prism(pose, rect(-B.x, B.x, -B.y, B.y), -B.t, B.t, POSE_BOARD_COLOR));
  // Teile auf der Bestückseite, von hinten nach vorn
  const parts = POSE_PARTS.map((p) => {
    const faces = shadeFaces(prism(pose, p.poly, B.t + p.z[0], B.t + p.z[1], p.color));
    const c = p.poly.reduce((s, q) => [s[0] + q[0] / p.poly.length, s[1] + q[1] / p.poly.length], [0, 0]);
    return { faces, depth: dot(poseWorld(pose, [c[0], c[1], B.t + (p.z[0] + p.z[1]) / 2]), POSE_EYE) };
  }).sort((a, b) => a.depth - b.depth).flatMap((p) => p.faces);
  const frontVisible = dot(pose.Z, POSE_EYE) > 0;
  all.push(...(frontVisible ? board : parts), ...(frontVisible ? parts : board));
  const back = frontVisible ? null : proj(poseWorld(pose, [0, 0, -B.t]));   // Rückseite sichtbar: beschriften
  // alle Eckpunkte für Boden und Rahmen
  const pts = [];
  for (const [x, y] of rect(-B.x, B.x, -B.y, B.y)) for (const z of [-B.t, B.t + 12]) pts.push(poseWorld(pose, [x, y, z]));
  return { polys: all, pts, back };
}

function polyPath(pts) { return 'M' + pts.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join('L') + 'Z'; }

// Beschriftung an den vier Rändern; der Rand, der unten liegt, wird hervorgehoben
function poseLabels(pose) {
  const B = POSE_BOARD, out = [];
  const edges = [['Spitze · USB', [0, B.y + 16, 0]], ['Servos', [0, -B.y - 14, 0]], ['Funkmodul', [-B.x - 16, 0, 0]], ['Summer', [B.x + 14, 0, 0]]];
  for (const [text, p] of edges) {
    const w = poseWorld(pose, p);
    if (w[2] < -B.x - 5) continue;                        // diese Kante liegt unten: steht im Text
    out.push({ ...proj(w), text });
  }
  return out;
}

// Ganze Skizze als SVG; extra = zusätzliche Zeichnung (Drehpfeile)
function poseSvg(name, extra) {
  const pose = POSES[name], { polys, pts, back } = poseSvgParts(pose);
  const zmin = Math.min(...pts.map((p) => p[2])) - (name === 'unten' ? 12 : 0);   // über Kopf liegt sie auf Teensy und Summer
  const ex = Math.max(...pts.map((p) => Math.abs(p[0]))) + 16, ey = Math.max(...pts.map((p) => Math.abs(p[1]))) + 16;
  const floor = [[-ex, -ey], [ex, -ey], [ex, ey], [-ex, ey]].map(([x, y]) => proj([x, y, zmin]));
  const labels = poseLabels(pose);
  const extras = extra ? extra(pose) : { back: '', front: '', pts: [] };
  const P = [...floor, ...pts.map(proj), ...labels, ...extras.pts];
  const x0 = Math.min(...P.map((p) => p.x)) - 34, x1 = Math.max(...P.map((p) => p.x)) + 34;
  const y0 = Math.min(...P.map((p) => p.y)) - 14, y1 = Math.max(...P.map((p) => p.y)) + 8;
  const up = { x: x0 + 18, y: y0 + 10 };
  return `<svg class="pose" viewBox="${x0.toFixed(0)} ${y0.toFixed(0)} ${(x1 - x0).toFixed(0)} ${(y1 - y0).toFixed(0)}" role="img" aria-label="Skizze der Platinenlage">
    <path d="${polyPath(floor)}" class="floor"/>
    ${extras.back}
    ${polys.map((f) => `<path d="${polyPath(f.pts)}" fill="${f.fill}" stroke="rgba(0,0,0,.35)" stroke-width=".5" stroke-linejoin="round"/>`).join('')}
    ${back ? `<text x="${back.x.toFixed(1)}" y="${back.y.toFixed(1)}" text-anchor="middle" dominant-baseline="middle" class="back">Rückseite</text>` : ''}
    ${extras.front}
    ${labels.map((l) => `<text x="${l.x.toFixed(1)}" y="${l.y.toFixed(1)}" text-anchor="middle" dominant-baseline="middle" class="lbl">${l.text}</text>`).join('')}
    <g class="up"><path d="M${up.x},${up.y + 26}V${up.y}"/><path d="M${up.x - 4},${up.y + 6}L${up.x},${up.y}L${up.x + 4},${up.y + 6}"/><text x="${up.x + 6}" y="${up.y + 4}">oben</text></g>
  </svg>`;
}

// drei Drehpfeile um die Platinenachsen, hinterer Teil vor der Platine gezeichnet
function poseRotation(pose) {
  const rings = [[[0, 1, 0], [0, 0, 1], 72, 'var(--series-1)'], [[1, 0, 0], [0, 0, 1], 42, 'var(--series-2)'], [[1, 0, 0], [0, 1, 0], 76, 'var(--series-3)']];   // Ebenen YZ, XZ, XY
  let back = '', front = '';
  const pts = [];
  for (const [u, v, r, color] of rings) {
    const P = [];
    for (let k = 0; k <= 48; k++) {
      const a = 2 * Math.PI * k / 48 + 0.4, b = [0, 1, 2].map((i) => r * (Math.cos(a) * u[i] + Math.sin(a) * v[i]));
      P.push(proj(poseWorld(pose, [b[0], b[1], b[2] * 0.9 + 2])));
    }
    pts.push(...P);
    for (let k = 0; k < 48; k++) {
      const seg = `<path d="M${P[k].x.toFixed(1)},${P[k].y.toFixed(1)}L${P[k + 1].x.toFixed(1)},${P[k + 1].y.toFixed(1)}" stroke="${color}" stroke-width="2.2" stroke-linecap="round" fill="none"${P[k].c < 0 ? ' opacity=".35"' : ''}/>`;
      if (P[k].c < 0) back += seg; else front += seg;
    }
    // Pfeilspitze am vorderen Teil
    const k = P.reduce((best, p, i) => (i > 0 && i < 48 && p.c > P[best].c ? i : best), 1), a = P[k], b = P[k + 1];
    const d = norm([b.x - a.x, b.y - a.y, 0]), n = [-d[1], d[0]];
    front += `<path d="M${(b.x + d[0] * 7).toFixed(1)},${(b.y + d[1] * 7).toFixed(1)}L${(b.x + n[0] * 5).toFixed(1)},${(b.y + n[1] * 5).toFixed(1)}L${(b.x - n[0] * 5).toFixed(1)},${(b.y - n[1] * 5).toFixed(1)}Z" fill="${color}"/>`;
  }
  return { back, front, pts };
}

// Skizze und Text zu einer Rückfrage der Firmware; null, wenn es keine gibt
function poseFigure(text) {
  let m = /^Lage (\d)\/6/.exec(text);
  if (m) {
    const [name, cap] = ACC_POSES[+m[1] - 1] || [];
    if (name) return { kind: `Beschleunigung · Lage ${m[1]} von 6`, svg: poseSvg(name), q: cap, note: 'Ruhig halten, dann „Weiter“. Genau ausrichten muss man nicht, ein paar Grad schief stören nicht.' };
  }
  if (/^Achsen 1\/3/.test(text)) return { kind: 'Achsen · Schritt 1 von 3', svg: poseSvg('spitzeauf'), q: 'Senkrecht halten, Spitze (Teensy-USB, GPS) nach oben.', note: 'Die Rollachse steht senkrecht. Ruhig halten, dann „Weiter“.' };
  if (/^Achsen 2\/3/.test(text)) return { kind: 'Achsen · Schritt 2 von 3', svg: poseSvg('oben'), q: 'Spitze waagerecht, die Seite, die Körper +x sein soll, nach oben.', note: 'Welche Seite +x ist, ist noch nicht festgelegt (Tischtest_revB1.md, offene Frage 1). Das Bild zeigt als Beispiel die Bestückseite oben. Notiere, welche Seite du nimmst.' };
  if (/^Achsen 3\/3/.test(text)) return { kind: 'Achsen · Schritt 3 von 3', svg: poseSvg('oben', poseRotation), q: '20 s zügig um alle drei Achsen drehen.', note: 'Etwa eine Umdrehung in 2 s, abwechselnd längs, quer und flach. Mit „Weiter“ beginnt die Zeit.' };
  if (/^Magnetometer:/.test(text)) {
    const s = /(\d+) s/.exec(text);
    return { kind: 'Magnetometer', svg: poseSvg('oben', poseRotation), q: `${s ? s[1] + ' s' : 'Die ganze Zeit'} langsam um alle drei Achsen drehen, auch über Kopf.`, note: 'Am besten Achten in die Luft, bis jede Richtung einmal nach oben und unten gezeigt hat. Weg von Stahl, Lautsprechern und Netzteilen. Mit „Weiter“ beginnt die Zeit.' };
  }
  return null;
}
