import { createMesh } from "./mesh.js";
import { drawText, FONT } from "./letters.js";
import { addCampus } from "./sgsitscampus.js";
import { SG_BEACON } from "./sgsitslights.js";

// SGSITS main (academic) building, Indore, as repainted (photos 2025-26, docs/research/SGSITS-GATES.md): three storeys of beige
// plaster with royal-blue fins, a warm-grey centre with vertical louvres and a gold tree medallion, a flat-roofed porch with a cream
// fascia, blue edges and gold letters, a grey slab above it with one tall glazed window framed in blue under the white logo, and red
// letters SHRI G.S. INSTITUTE OF TECH. & SCIENCE standing on the roof. Local space: x across the front (porch near 0, the long
// wing to +x), y up from 0, z = 0 is the front wall plane, +z the forecourt. Footprint from OSM way 201078636 (about 46 x 16 m), the west
// end moved out to where the satellite view puts it (22 m west of the porch against 28 m east, so the wings really are unequal).
export const SG = { x0: -22.2, x1: 28, d: 16, porchW: 5.5, porchD: 9.5, h: 10.8 };

const BLUE = 0x1f58a8;
const GREY = 0x9d988f;
const LOUVRE = 0x86847e;
const GOLDL = 0xc99f36;
const RED = 0xbf2f35;
const CREAM = 0xe2d4ae;
const KHAKI = 0xd9cba4;
const GLASS = 0x2f3d45;
const GLASS_L = 0x4a5c66;
const FRAME = 0xeee7d6;
const WOOD = 0x5f3522;
const WOOD_L = 0x7a4a30;
const SLAB = 0xd9cfb8;
const PAVE = 0xb7ae9a;
const PAVE_D = 0xa39a86;
const KERB = 0xd8d0bf;
const POT = 0xb5553a;
const LEAF = 0x4d7a35;
const LEAF_D = 0x3d6a2c;
const TRUNK = 0x5a4430;

// the shared 5x7 font has no ampersand; the roof name needs one
FONT["&"] ??= ["01100", "10010", "10100", "01000", "10101", "10010", "01101"];

const B = createMesh();
const { box, quad, latheCap } = B;
const rgb = (hex, k = 1) => [Math.min(255, ((hex >> 16) & 255) * k), Math.min(255, ((hex >> 8) & 255) * k), Math.min(255, (hex & 255) * k)];

// flat quad on the plane z (reads from +z): used for glass, mullions and shutter faces
function panel(x0, x1, y0, y1, z, hex, k = 1) {
  quad([x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z], rgb(hex, k), { n: [0, 0, 1] });
}

// window: cream hood and sill, a dark pane with a mid mullion and a transom
function window(cx, y0, w, h) {
  box(cx - w / 2 - 0.12, cx + w / 2 + 0.12, y0 + h, y0 + h + 0.16, 0, 0.45, SLAB);
  box(cx - w / 2 - 0.08, cx + w / 2 + 0.08, y0 - 0.12, y0, 0, 0.3, SLAB);
  panel(cx - w / 2, cx + w / 2, y0, y0 + h, 0.02, GLASS);
  panel(cx - 0.03, cx + 0.03, y0, y0 + h, 0.04, FRAME);
  panel(cx - w / 2, cx + w / 2, y0 + h * 0.62, y0 + h * 0.62 + 0.05, 0.04, FRAME);
  panel(cx - w / 2, cx + w / 2, y0, y0 + h * 0.36, 0.06, CREAM, 0.96);
  panel(cx - w / 2 + 0.15, cx + w / 2 - 0.15, y0 + h * 0.14, y0 + h * 0.24, 0.07, GLASS_L);
}

// louvre panel on the plane z: a dark back and n light vertical slats
function louvre(x0, x1, y0, y1, z, n) {
  panel(x0, x1, y0, y1, z, GLASS);
  for (let k = 0; k < n; k++) {
    const x = x0 + ((x1 - x0) * (k + 0.5)) / n;
    panel(x - 0.07, x + 0.07, y0, y1, z + 0.03, LOUVRE);
  }
}

// ground floor wooden shutter window with a stone lintel
function shutter(cx, w, h) {
  box(cx - w / 2 - 0.1, cx + w / 2 + 0.1, 0.9 + h, 1.05 + h, 0, 0.3, SLAB);
  panel(cx - w / 2, cx + w / 2, 0.9, 0.9 + h, 0.02, WOOD);
  panel(cx - 0.03, cx + 0.03, 0.9, 0.9 + h, 0.04, WOOD_L);
  for (let k = 1; k < 5; k++) panel(cx - w / 2, cx + w / 2, 0.9 + (h * k) / 5, 0.9 + (h * k) / 5 + 0.04, 0.04, WOOD_L);
}

const FL = [0.3, 3.9, 7.4];
const TOP = 10.8;

function body() {
  const { x0, x1, d } = SG;
  box(x0 - 0.3, x1 + 0.3, 0, 0.3, -d - 0.3, 0.35, KERB);
  box(x0, x1, 0.3, 3.9, -d, 0, KHAKI);
  box(x0, x1, 3.9, TOP, -d, 0, CREAM);
  // the storey band and the roof parapet
  box(x0 - 0.1, x1 + 0.1, 3.8, 4.05, -d - 0.1, 0.2, SLAB);
  box(x0 - 0.15, x1 + 0.15, TOP, TOP + 0.5, -d - 0.15, 0.3, KHAKI);
  box(x0 - 0.2, x1 + 0.2, TOP + 0.5, TOP + 0.62, -d - 0.2, 0.4, SLAB);
  // blue end piers
  for (const x of [x0, x1 - 0.7]) box(x, x + 0.7, 0.3, TOP + 0.5, -d - 0.05, 0.25, BLUE);
  // bays: a fin between windows on the two upper floors, shutters below
  const bays = (a, b, n) => {
    const p = (b - a) / n;
    for (let i = 0; i < n; i++) {
      const cx = a + (i + 0.5) * p;
      shutter(cx, 1.3, 1.9);
      for (const y of [4.7, 8.2]) window(cx, y, 1.5, 1.45);
      if (i > 0) box(a + i * p - 0.3, a + i * p + 0.3, 0.3, TOP + 0.5, 0, 0.3, BLUE);
    }
  };
  bays(14.9, x1 - 0.7, 4);
  bays(x0 + 0.7, -11.6, 3);
  for (const cx of [-9.4, -7.4, 8.4, 10.6, 12.8]) shutter(cx, 1.3, 1.9);
  // the grey centre (upper floors) with its louvres, the gold tree medallion and a red name on the roof
  box(-11.4, 14.6, 3.9, TOP + 0.5, -0.6, 0.25, GREY);
  for (const x of [-11.4, 14.0]) box(x, x + 0.6, 0.3, TOP + 0.5, -0.6, 0.32, BLUE);
  louvre(-10.6, -6.4, 4.4, 10.5, 0.27, 14);
  for (const y of [4.6, 8.0]) louvre(6.9, 9.9, y, y + 2.0, 0.27, 9);
  louvre(10.6, 13.6, 4.4, 10.5, 0.27, 10);
  const m = B;
  for (const [r, hex, z] of [[1.15, GOLDL, 0.36], [0.95, GREY, 0.37], [0.7, GOLDL, 0.38]]) {
    for (let k = 0; k < 12; k++) {
      const a0 = (k / 12) * Math.PI * 2, a1 = ((k + 1) / 12) * Math.PI * 2;
      m.tri([-8.5, 9.2, z], [-8.5 + Math.cos(a0) * r, 9.2 + Math.sin(a0) * r, z], [-8.5 + Math.cos(a1) * r, 9.2 + Math.sin(a1) * r, z], rgb(hex), { n: [0, 0, 1] });
    }
  }
  box(-8.58, -8.42, 8.4, 9.6, 0.36, 0.42, GREY);
  // roof letters on a thin steel rail
  box(-9.6, 13.4, TOP + 0.62, TOP + 0.72, 0.1, 0.25, LOUVRE);
  drawText(B, "SHRI G.S. INSTITUTE OF TECH. & SCIENCE", 1.9, TOP + 1.12, 0.27, 0.1, RED);
}

function porch() {
  const { porchW: w, porchD: pd } = SG;
  // paved forecourt and the porch floor with two steps
  box(-w - 2, w + 2, 0.3, 0.5, 0, pd + 0.6, PAVE_D);
  box(-w, w, 0.5, 0.7, 0, pd, PAVE);
  box(-w + 0.4, w - 0.4, 0.3, 0.45, pd, pd + 1.4, PAVE);
  // doors in the back wall: wooden double leaf with a panelled upper light
  box(-2.4, 2.4, 0.7, 3.5, -0.05, 0.12, WOOD);
  panel(-2.3, -0.06, 0.8, 3.4, 0.14, WOOD_L);
  panel(0.06, 2.3, 0.8, 3.4, 0.14, WOOD_L);
  panel(-2.3, -0.06, 2.4, 3.4, 0.16, GLASS_L);
  panel(0.06, 2.3, 2.4, 3.4, 0.16, GLASS_L);
  // blue-edged roof slab, a cream fascia with the gold lettering, and four square grey columns
  box(-w - 0.3, w + 0.3, 3.9, 4.3, 0, pd + 0.4, BLUE);
  box(-w - 0.3, w + 0.3, 4.3, 5.4, pd - 0.2, pd + 0.4, CREAM);
  box(-w - 0.4, w + 0.4, 5.4, 5.6, pd - 0.3, pd + 0.5, BLUE);
  drawText(B, "S G S INSTITUTE OF TECH. AND SC.", 0, 4.85, pd + 0.41, 0.05, GOLDL);
  for (const x of [-w + 0.4, -2, 2, w - 0.4]) box(x - 0.35, x + 0.35, 0.7, 3.9, pd - 0.7, pd, GREY);
  // porch back wall under the slab is cream, with the planter boxes along the front
  for (const x of [-4.3, -2.6, 1.4, 3.8]) {
    box(x - 0.35, x + 0.35, 0.7, 1.1, pd + 1.6, pd + 2.2, POT);
    box(x - 0.45, x + 0.45, 1.1, 1.75, pd + 1.55, pd + 2.25, LEAF);
  }
}

function tower() {
  // grey slab above the porch, topping out at the roof line under the red letters, with a deep cream reveal round the big window
  box(-5.6, 5.6, 4.5, TOP + 0.6, -0.1, 1.5, GREY);
  box(-5.7, 5.7, TOP + 0.6, TOP + 0.75, -0.2, 1.6, SLAB);
  // blue frame up both sides of the window reveal and over it, carrying the white logo
  for (const x of [-4.4, 2.4]) box(x, x + 0.8, 4.5, TOP + 0.75, 1.5, 1.62, BLUE);
  box(-4.4, 3.2, 10.15, TOP + 0.75, 1.5, 1.62, BLUE);
  for (const [r, hex, z] of [[0.48, 0xf2f0ea, 1.64], [0.26, BLUE, 1.65]]) {
    for (let k = 0; k < 10; k++) {
      const a0 = (k / 10) * Math.PI * 2, a1 = ((k + 1) / 10) * Math.PI * 2;
      B.tri([-0.6, 10.85, z], [-0.6 + Math.cos(a0) * r, 10.85 + Math.sin(a0) * r, z], [-0.6 + Math.cos(a1) * r, 10.85 + Math.sin(a1) * r, z], rgb(hex), { n: [0, 0, 1] });
    }
  }
  box(-3.6, 2.4, 5.4, 10.15, 1.45, 1.55, SLAB);
  const x0 = -3.1;
  const x1 = 1.9;
  const y0 = 5.8;
  const y1 = 9.8;
  panel(x0, x1, y0, y1, 1.58, GLASS);
  for (let c = 0; c <= 4; c++) box(x0 + ((x1 - x0) * c) / 4 - 0.05, x0 + ((x1 - x0) * c) / 4 + 0.05, y0, y1, 1.5, 1.66, FRAME);
  for (let r = 0; r <= 5; r++) box(x0, x1, y0 + ((y1 - y0) * r) / 5 - 0.05, y0 + ((y1 - y0) * r) / 5 + 0.05, 1.5, 1.66, FRAME);
  // louvred windows on the right side of the slab
  for (const y of [5.4, 8.4]) louvre(3.5, 5.2, y, y + 2.0, 1.52, 6);
}

// a thin mast at the middle of the roof carrying the red warning light (it glows at night, world/nightlights.js)
function beacon() {
  const [x, y, z] = SG_BEACON;
  box(x - 0.35, x + 0.35, TOP + 0.62, TOP + 0.8, z - 0.35, z + 0.35, GREY);
  box(x - 0.06, x + 0.06, TOP + 0.8, y - 0.2, z - 0.06, z + 0.06, LOUVRE);
  box(x - 0.18, x + 0.18, y - 0.2, y - 0.1, z - 0.18, z + 0.18, GREY);
  box(x - 0.11, x + 0.11, y - 0.1, y + 0.12, z - 0.11, z + 0.11, RED);
}

function trees() {
  // a cypress right of the porch, and clipped hedges along the forecourt edge
  const cone = [[0.0, 0], [0.5, 0.1], [0.95, 1.5], [1.1, 3.2], [0.85, 5.8], [0.35, 7.6], [0, 8.4]];
  latheCap(11.5, 0.3, 8, cone, LEAF_D, 9);
  latheCap(-11, 0.3, 7, cone, LEAF_D, 9);
  box(11.35, 11.65, 0.3, 0.9, 7.85, 8.15, TRUNK);
  for (const [a, b] of [[6.8, 14], [-16, -7.2]]) box(a, b, 0.3, 0.95, 12.2, 13.1, LEAF);
}

export function buildSgsits() {
  B.reset();
  body();
  porch();
  tower();
  beacon();
  trees();
  addCampus(B);
  return dropFlat(B.finish());
}

// Zero-area triangles (flat boxes, touching walls) draw nothing; dropping them keeps the mesh clean for the landmark check.
function dropFlat(g) {
  const p = g.position;
  const keep = [];
  for (let t = 0; t < p.length; t += 9) {
    const ux = p[t + 3] - p[t], uy = p[t + 4] - p[t + 1], uz = p[t + 5] - p[t + 2];
    const vx = p[t + 6] - p[t], vy = p[t + 7] - p[t + 1], vz = p[t + 8] - p[t + 2];
    if (Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) > 1e-9) keep.push(t / 9);
  }
  const pick = (a, k) => {
    const out = new a.constructor(keep.length * 3 * k);
    keep.forEach((i, j) => out.set(a.subarray(i * 3 * k, (i + 1) * 3 * k), j * 3 * k));
    return out;
  };
  return { position: pick(g.position, 3), normal: pick(g.normal, 3), color: pick(g.color, g.color.length / g.position.length * 3), tris: keep.length };
}
