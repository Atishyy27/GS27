import { createMesh, place, rgb } from "./mesh.js";
import { FONT } from "./letters.js";

// SGSITS gates, each in its own frame: origin on the boundary wall line at the middle of the carriageway, x along the wall, y up,
// +z out to the street. References and positions: docs/research/SGSITS-GATES.md.
//  - Swarna Dwar (the "Golden Gate", also called the Hostel Gate) on Yashwant Niwas Road: built by alumni in the golden jubilee
//    year. Yellow-gold steel ribs sweep up from two white guard cabins, cross each other like fronds and meet at a small truss
//    carrying the blue institute logo and a black board lettered "स्वर्ण-द्वार" in gold. Black swing gates with a curved bar
//    pattern, a grey granite plaque with the full name on the street side, painted murals on the boundary wall beside it.
//  - Park Road main gate (no clear photo found yet): cream pillars with blue bands like the repainted main block, a board lettered
//    S.G.S.I.T.S. INDORE, black sliding leaves and a guard cabin.
//  - small side gates: the foot gate in front of the main block and the other vehicle gates OSM tags on the boundary.

const GOLD = 0xf2b52a;
const WHITE = 0xeeebe3;
const WHITE_D = 0xd6d2c7;
const GREY = 0x9a968e;
const GRANITE = 0xb4b3ad;
const BLACK = 0x26262a;
const INK = 0x1d1d20;
const BLUE = 0x1f58a8;
const NAVY = 0x23356e;
const CREAM = 0xe6dbbb;
const PAVER = 0xa9a49a;
const RED = 0xb8332e;
const YELLOW = 0xeeb21f;
const LAMP = 0xf3e6b8;

// extra glyphs for the boards (5x7, same grid as letters.js)
const GLYPH = {
  ...FONT,
  "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
  ",": ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
  "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
};

// Devanagari for the Swarna Dwar board, 8 rows each: row 0 sits above the headline (reph), row 1 is the shirorekha.
const DEVA = [
  ["000000", "111111", "010001", "100001", "010001", "001111", "000001", "000001"], // स
  ["000000", "111111", "000001", "011101", "100101", "011111", "000001", "000001"], // व
  ["000110", "111111", "010101", "010101", "011111", "000101", "000101", "000101"], // र्ण
  ["0000", "0000", "0000", "0000", "1111", "0000", "0000", "0000"], // -
  ["000000", "111111", "000100", "000010", "011110", "010000", "001110", "000000"], // द
  ["00", "11", "01", "01", "01", "01", "01", "01"], // ा
  ["000000", "111110", "000100", "001000", "010000", "001100", "000010", "000000"], // र
];

// pixel lettering on the plane z (face +1 reads from +z, -1 from -z), one quad per run of lit pixels
function pixels(m, glyphs, cx, cy, z, cell, hex, face) {
  const col = rgb(hex);
  const rows = glyphs[0].length;
  const w = glyphs.reduce((s, g) => s + g[0].length + 1, -1) * cell;
  let gx = cx - w / 2;
  for (const g of glyphs) {
    for (let r = 0; r < rows; r++) {
      const y1 = cy + (rows / 2 - r) * cell;
      for (let c = 0; c < g[r].length; c++) {
        if (g[r][c] !== "1") continue;
        let e = c;
        while (e + 1 < g[r].length && g[r][e + 1] === "1") e++;
        let xa = gx + c * cell;
        let xb = gx + (e + 1) * cell;
        if (face < 0) [xa, xb] = [2 * cx - xb, 2 * cx - xa];
        m.quad([xa, y1 - cell, z], [xb, y1 - cell, z], [xb, y1, z], [xa, y1, z], col, { n: [0, 0, face] });
        c = e;
      }
    }
    gx += (g[0].length + 1) * cell;
  }
}
const text = (m, s, cx, cy, z, cell, hex, face = 1) => pixels(m, [...s].map((ch) => GLYPH[ch] ?? GLYPH[" "]), cx, cy, z, cell, hex, face);

// a square bar from a to b (any direction), w wide and t thick, as a rotated box
function bar(B, a, b, w, t, hex) {
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
  const len = Math.hypot(dx, dy, dz);
  const yaw = Math.atan2(dx, dz);
  const pitch = Math.atan2(dy, Math.hypot(dx, dz));
  const m = place(a[0], a[1], a[2], yaw);
  m.multiply(new (m.constructor)().makeRotationX(-pitch));
  B.withM(m, () => B.box(-w / 2, w / 2, -t / 2, t / 2, 0, len, hex));
}

// a rib swept along a quadratic curve in the x-y plane at depth z: w across the curve, t deep, n segments, both end caps
function rib(B, p0, p1, p2, z, w, t, hex, n = 12) {
  const at = (s) => [
    (1 - s) * (1 - s) * p0[0] + 2 * (1 - s) * s * p1[0] + s * s * p2[0],
    (1 - s) * (1 - s) * p0[1] + 2 * (1 - s) * s * p1[1] + s * s * p2[1],
  ];
  const ring = [];
  for (let i = 0; i <= n; i++) {
    const s = i / n;
    const p = at(s);
    const q = at(Math.min(1, s + 0.01));
    const o = at(Math.max(0, s - 0.01));
    const tx = q[0] - o[0], ty = q[1] - o[1];
    const l = Math.hypot(tx, ty) || 1;
    const nx = -ty / l, ny = tx / l;
    ring.push({ p, nx, ny });
  }
  const C = (r, a, b) => [r.p[0] + r.nx * a * w / 2, r.p[1] + r.ny * a * w / 2, z + b * t / 2];
  const lit = rgb(hex);
  const side = rgb(hex, 0.84);
  for (let i = 0; i < n; i++) {
    const r0 = ring[i], r1 = ring[i + 1];
    const nn = [(r0.nx + r1.nx) / 2, (r0.ny + r1.ny) / 2, 0];
    B.quad(C(r0, -1, 1), C(r1, -1, 1), C(r1, 1, 1), C(r0, 1, 1), lit, { n: [0, 0, 1] });
    B.quad(C(r0, -1, -1), C(r1, -1, -1), C(r1, 1, -1), C(r0, 1, -1), lit, { n: [0, 0, -1] });
    B.quad(C(r0, 1, -1), C(r1, 1, -1), C(r1, 1, 1), C(r0, 1, 1), lit, { n: nn });
    B.quad(C(r0, -1, -1), C(r1, -1, -1), C(r1, -1, 1), C(r0, -1, 1), side, { n: [-nn[0], -nn[1], 0] });
  }
  for (const [r, sg] of [[ring[0], -1], [ring[n], 1]]) {
    const tx = r.ny * sg, ty = -r.nx * sg;
    B.quad(C(r, -1, -1), C(r, 1, -1), C(r, 1, 1), C(r, -1, 1), side, { n: [tx, ty, 0] });
  }
}

// flat disc (n-gon) on the plane z, facing +z or -z
function disc(B, cx, cy, z, r, hex, face = 1, n = 12) {
  const c = rgb(hex);
  for (let i = 0; i < n; i++) {
    const a0 = (i / n) * Math.PI * 2, a1 = ((i + 1) / n) * Math.PI * 2;
    B.tri([cx, cy, z], [cx + Math.cos(a0) * r, cy + Math.sin(a0) * r, z], [cx + Math.cos(a1) * r, cy + Math.sin(a1) * r, z], c, { n: [0, 0, face] });
  }
}

// black swing-gate leaf in the x-y plane, hinge at x = 0, running to x = len (negative len runs to -x): frame and curved bars
function leaf(B, len, h) {
  const s = Math.sign(len), L = Math.abs(len);
  const X = (x) => x * s;
  B.box(Math.min(0, X(L)), Math.max(0, X(L)), 0.15, 0.27, -0.04, 0.04, BLACK);
  B.box(Math.min(0, X(L)), Math.max(0, X(L)), h - 0.12, h, -0.04, 0.04, BLACK);
  for (const x of [0.06, L - 0.06]) B.box(X(x) - 0.06, X(x) + 0.06, 0.15, h, -0.04, 0.04, BLACK);
  // sweeping bars, the leaf motif of the gate in miniature
  for (let k = 0; k < 4; k++) {
    const x0 = L * (0.12 + k * 0.22);
    rib(B, [X(x0), 0.27], [X(x0 + L * 0.02), h * 0.6], [X(Math.min(L - 0.1, x0 + L * 0.3)), h - 0.12], 0, 0.07, 0.06, BLACK, 4);
  }
}

// cheap black grille leaf (two-sided quads only) from x = 0 to x = len
function grille(B, len, h, bars = 6) {
  const c = rgb(BLACK);
  const q = (x0, x1, y0, y1) => {
    B.quad([x0, y0, 0.02], [x1, y0, 0.02], [x1, y1, 0.02], [x0, y1, 0.02], c, { n: [0, 0, 1] });
    B.quad([x0, y0, -0.02], [x1, y0, -0.02], [x1, y1, -0.02], [x0, y1, -0.02], c, { n: [0, 0, -1] });
  };
  const a = Math.min(0, len), b = Math.max(0, len);
  q(a, b, 0.15, 0.25);
  q(a, b, h - 0.1, h);
  for (let k = 0; k <= bars; k++) {
    const x = a + ((b - a) * k) / bars;
    q(x - 0.03, x + 0.03, 0.15, h);
  }
}

// white guard cabin: x0..x1, z0..z1, a thin overhanging roof, a window and an info board on the road side
function cabin(B, x0, x1, z0, z1, h, roadSide) {
  B.box(x0, x1, 0, h, z0, z1, WHITE);
  B.box(x0 - 0.35, x1 + 0.35, h, h + 0.16, z0 - 0.35, z1 + 0.35, WHITE_D);
  B.box(x0 - 0.05, x1 + 0.05, h + 0.16, h + 0.32, z0 - 0.05, z1 + 0.05, WHITE);
  const xf = roadSide > 0 ? x1 + 0.02 : x0 - 0.02;
  const zc = (z0 + z1) / 2;
  // window on the road side
  B.quad([xf, 1.0, zc - 0.7], [xf, 1.0, zc + 0.7], [xf, 2.0, zc + 0.7], [xf, 2.0, zc - 0.7], rgb(0x3a4650), { n: [roadSide, 0, 0] });
  // info boards on the street and campus faces
  for (const [z, f] of [[z1 + 0.02, 1], [z0 - 0.02, -1]]) {
    B.quad([x0 + 0.4, 0.9, z], [x1 - 0.4, 0.9, z], [x1 - 0.4, 2.2, z], [x0 + 0.4, 2.2, z], rgb(0xf6f3ea), { n: [0, 0, f] });
    B.quad([x0 + 0.55, 1.95, z + f * 0.01], [x1 - 0.55, 1.95, z + f * 0.01], [x1 - 0.55, 2.1, z + f * 0.01], [x0 + 0.55, 2.1, z + f * 0.01], rgb(NAVY), { n: [0, 0, f] });
  }
}

function lampPost(B, x, z) {
  B.box(x - 0.08, x + 0.08, 0, 3.2, z - 0.08, z + 0.08, BLACK);
  B.box(x - 0.2, x + 0.2, 3.2, 3.7, z - 0.2, z + 0.2, LAMP);
  B.box(x - 0.26, x + 0.26, 3.7, 3.82, z - 0.26, z + 0.26, BLACK);
}

// ---------------- Swarna Dwar (Golden Gate) ----------------
export function addGoldenGate(B) {
  // sizes from docs/research/SGSITS-GATES.md s.1 (photos scaled by the road): cabins 3 x 3.2 m and 2.8 m tall, drive 6.4 m between
  // them, crown truss 9.4 m, logo top 10.85 m, fans about 3x the drive wide
  const CAB = 2.8;
  const IN = 3.2;
  const OUT = 6.2;
  const y = CAB + 0.3;
  // paved apron with hexagon pavers (just a tone)
  B.box(-9, 9, 0, 0.06, -9, 4.5, PAVER);
  for (const s of [-1, 1]) {
    cabin(B, s > 0 ? IN : -OUT, s > 0 ? OUT : -IN, -1.6, 1.6, CAB, -s);
    lampPost(B, s * (IN - 0.25), 2.2);
    lampPost(B, s * (IN - 0.25), -6.5);
  }
  // the ribs, per side: the main rib up to the truss, four fronds fanning out from steep to almost level, and two that cross them
  for (const s of [-1, 1]) {
    const X = (p) => [p[0] * s, p[1]];
    const R = (a, b, c, z, w = 0.34) => rib(B, X(a), X(b), X(c), z, w, 0.24, GOLD, 10);
    R([3.4, y], [7.6, 8.8], [2.3, 9.3], 0, 0.42);
    R([3.9, y], [5.6, 8.4], [2.0, 8.1], -0.4);
    R([4.4, y], [8.4, 7.6], [5.2, 10.0], 0.5);
    R([4.9, y], [9.0, 6.0], [7.4, 8.8], -0.25, 0.3);
    R([5.4, y], [8.8, 4.4], [9.6, 6.2], 0.3, 0.28);
    R([6.0, y], [5.4, 7.6], [3.4, 9.6], 0.3, 0.26);
    R([3.6, y + 1.0], [4.6, 7.8], [6.6, 9.6], -0.75, 0.26);
    // two straight ties across the fan
    bar(B, [s * 4.6, 5.4, 0], [s * 7.4, 6.1, 0], 0.18, 0.18, GOLD);
    bar(B, [s * 3.9, 7.2, 0], [s * 6.2, 7.9, 0], 0.18, 0.18, GOLD);
  }
  // the truss at the crown: two chords, posts and diagonals, a deck on top for the logo
  B.box(-2.0, 2.0, 7.95, 8.2, -0.3, 0.3, GOLD);
  B.box(-2.3, 2.3, 9.15, 9.4, -0.35, 0.35, GOLD);
  for (const x of [-1.85, 1.85]) B.box(x - 0.13, x + 0.13, 8.2, 9.15, -0.3, 0.3, GOLD);
  bar(B, [-1.7, 8.2, 0.25], [1.7, 9.15, 0.25], 0.12, 0.12, GOLD);
  bar(B, [-1.7, 8.2, -0.25], [1.7, 9.15, -0.25], 0.12, 0.12, GOLD);
  // logo: blue plate with a white gear-wheel ring and the navy centre, on both faces
  B.box(-0.75, 0.75, 9.4, 10.85, -0.12, 0.12, NAVY);
  for (const f of [1, -1]) {
    disc(B, 0, 10.15, f * 0.13, 0.55, WHITE, f, 12);
    disc(B, 0, 10.15, f * 0.14, 0.4, BLUE, f, 10);
    disc(B, 0, 10.15, f * 0.15, 0.16, 0xd9b24a, f, 8);
  }
  // the name board hangs under the truss: black, gold Devanagari both faces
  for (const x of [-1.2, 1.2]) B.box(x - 0.04, x + 0.04, 7.65, 7.95, -0.04, 0.04, BLACK);
  B.box(-1.55, 1.55, 6.75, 7.65, -0.1, 0.1, INK);
  pixels(B, DEVA, 0, 7.2, 0.11, 0.07, GOLD, 1);
  pixels(B, DEVA, 0, 7.2, -0.11, 0.07, GOLD, -1);
  // two small gear wheels on the right fan
  for (const [x, y, r] of [[4.75, 7.55, 0.34], [5.3, 7.3, 0.26]]) {
    for (const f of [1, -1]) disc(B, x, y, f * 0.2, r, 0x55524a, f, 8);
    B.box(x - r * 1.15, x + r * 1.15, y - 0.06, y + 0.06, -0.18, 0.18, 0x55524a);
    B.box(x - 0.06, x + 0.06, y - r * 1.15, y + r * 1.15, -0.18, 0.18, 0x55524a);
  }
  // swing gates, folded back inside against the cabins
  for (const s of [-1, 1]) B.withM(place(s * (IN - 0.15), 0, -1.7, -s * Math.PI * 0.46), () => leaf(B, -s * 3.1, 1.75));
  // granite name plaque on a white wall to the right of the street view (+x), lettered on the street face
  B.box(OUT, 12.8, 0, 2.9, -0.3, 0.35, WHITE);
  B.box(OUT - 0.1, 12.9, 2.9, 3.05, -0.4, 0.45, WHITE_D);
  B.quad([7.0, 0.7, 0.37], [12.4, 0.7, 0.37], [12.4, 2.6, 0.37], [7.0, 2.6, 0.37], rgb(GRANITE), { n: [0, 0, 1] });
  // the lettering as lines: two bold Hindi name lines, the English name, three small lines about the alumni and the jubilee
  for (const [x0, x1, y, h] of [[7.6, 11.8, 2.25, 0.18], [8.6, 10.8, 1.98, 0.16], [7.5, 11.9, 1.62, 0.13], [7.4, 12.0, 1.3, 0.06], [7.4, 12.0, 1.15, 0.06], [8.2, 11.2, 1.0, 0.06]]) {
    B.quad([x0, y, 0.38], [x1, y, 0.38], [x1, y + h, 0.38], [x0, y + h, 0.38], rgb(INK), { n: [0, 0, 1] });
  }
  // murals on the boundary wall's street face: a blue panel left, a sky and red panel right
  const mural = (x0, x1, hex, y0 = 0.3, y1 = 2.1) => B.quad([x0, y0, 0.25], [x1, y0, 0.25], [x1, y1, 0.25], [x0, y1, 0.25], rgb(hex), { n: [0, 0, 1] });
  mural(-15, -OUT - 0.4, 0x3f78b7);
  mural(-13.2, -11.4, 0xe0b93f, 0.9, 1.6);
  mural(-10.2, -8.6, 0xd9623b, 0.6, 1.3);
  mural(13.1, 19, 0x9cc7e0);
  mural(13.1, 19, 0xb8443c, 0.3, 0.9);
  for (let k = 0; k < 3; k++) mural(14 + k * 1.6, 14.6 + k * 1.6, 0xc8423a, 1.3 + (k % 2) * 0.3, 1.8 + (k % 2) * 0.3);
  // the yellow S.G.S.I.T.S, INDORE barricade on red and white legs, just inside the gate
  for (const x of [-1.3, 1.3]) {
    B.box(x - 0.05, x + 0.05, 0, 1.15, -3.0, -2.9, RED);
    B.box(x - 0.05, x + 0.05, 0.4, 0.55, -3.001, -2.899, WHITE);
  }
  B.box(-1.45, 1.45, 0.62, 1.12, -2.99, -2.91, YELLOW);
  text(B, "S.G.S.I.T.S, INDORE", 0, 0.87, -2.905, 0.022, NAVY, 1);
}

// ---------------- Park Road main gate ----------------
export function addMainGate(B) {
  B.box(-8, 8, 0, 0.06, -6, 3, PAVER);
  for (const s of [-1, 1]) {
    const x = s * 4.6;
    B.box(x - 0.65, x + 0.65, 0, 4.6, -0.65, 0.65, CREAM);
    B.box(x - 0.2, x + 0.2, 0.6, 4.2, 0.651, 0.66, BLUE);
    B.box(x - 0.8, x + 0.8, 4.6, 4.8, -0.8, 0.8, BLUE);
    B.box(x - 0.5, x + 0.5, 4.8, 5.3, -0.5, 0.5, CREAM);
    B.box(x - 0.62, x + 0.62, 5.3, 5.42, -0.62, 0.62, BLUE);
    // wicket pillar and the pedestrian opening outside it
    const xw = s * 7.0;
    B.box(xw - 0.4, xw + 0.4, 0, 2.8, -0.4, 0.4, CREAM);
    B.box(xw - 0.5, xw + 0.5, 2.8, 2.95, -0.5, 0.5, BLUE);
    // sliding leaves, half open
    B.withM(place(s * 3.9, 0, -0.75, 0), () => grille(B, -s * 2.0, 1.9, 7));
  }
  // the board across the top, lettered both faces
  B.box(-4.0, 4.0, 3.55, 4.55, -0.22, 0.22, CREAM);
  B.box(-4.0, 4.0, 3.45, 3.55, -0.26, 0.26, BLUE);
  B.box(-4.0, 4.0, 4.55, 4.65, -0.26, 0.26, BLUE);
  text(B, "S.G.S.I.T.S. INDORE", 0, 4.05, 0.23, 0.062, RED, 1);
  text(B, "SGSITS", 0, 4.05, -0.23, 0.09, RED, -1);
  // guard cabin inside, right of the drive
  B.box(5.6, 8.0, 0, 2.6, -4.6, -2.4, CREAM);
  B.box(5.4, 8.2, 2.6, 2.78, -4.8, -2.2, BLUE);
  B.quad([5.58, 1.0, -4.1], [5.58, 1.0, -2.9], [5.58, 2.0, -2.9], [5.58, 2.0, -4.1], rgb(0x3a4650), { n: [-1, 0, 0] });
  lampPost(B, -5.8, -1.6);
}

// small boundary gate: two pillars and a pair of black leaves, w wide
export function addSideGate(B, w) {
  for (const s of [-1, 1]) {
    const x = s * (w / 2 + 0.35);
    B.box(x - 0.35, x + 0.35, 0, 2.6, -0.35, 0.35, CREAM);
    B.box(x - 0.45, x + 0.45, 2.6, 2.75, -0.45, 0.45, BLUE);
  }
  grille(B, -w / 2, 1.7, Math.round(w * 2));
  grille(B, w / 2, 1.7, Math.round(w * 2));
}

// standalone builders for the hero preview
const P = createMesh();
const finish = (fn) => {
  P.reset();
  fn(P);
  return P.finish();
};
export const buildGoldenGate = () => finish(addGoldenGate);
export const buildMainGate = () => finish(addMainGate);
