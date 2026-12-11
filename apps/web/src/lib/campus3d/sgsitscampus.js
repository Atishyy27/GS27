import { ShapeUtils, Vector2 } from "three";
import { rgb } from "./mesh.js";
import { CAMPUS_BOUNDARY, CAMPUS_BUILDINGS, CAMPUS_ROADS, CAMPUS_WALLLINE } from "./sgsitsdata.js";
import { addGoldenGate, addMainGate, addSideGate } from "./sgsitsgates.js";
import { place } from "./mesh.js";

// SGSITS campus around the main building (same local frame as sgsits.js): every OSM block as an extruded footprint with the main block's
// palette and window rhythm as repainted in 2025-26 (beige plaster, royal-blue fins and roof band, wooden shutters below, dark panes
// above; the other blocks' paint is matched to the main block, not seen in a photo), modern white blocks with
// yellow panels and blue glazing for the ATC and the hostel, tin-roofed sheds, lawns and trees on the free ground, two parking pads, the
// boundary wall, and the gates from sgsitsgates.js at their OSM positions (docs/research/SGSITS-GATES.md). Heights are by name and floor
// area (no OSM levels except the LT).
const FIN = 0x1f58a8;
const BAND = 0xcdbf98;
const CREAM = 0xe2d4ae;
const KHAKI = 0xd9cba4;
const SLAB = 0xd9cfb8;
const GLASS = 0x2f3d45;
const WOOD = 0x5f3522;
const WHITE = 0xe9e6de;
const YELLOW = 0xe3b12d;
const BLUE = 0x3f6b86;
const SHED = 0xc7b88f;
const TIN = 0x8f918f;
const LAWN = 0x6f9a48;
const LAWN_D = 0x5f8a3c;
const PAD = 0x8d8a82;
const LINE = 0xe9e6de;
const BIKE = 0x2a2a2e;
const TRUNK = 0x5a4430;
const LEAF = [0x4d7a35, 0x5b8a3a, 0x436f30];

const FLOOR = 3.6;
// z of the road-side wall line at x (linear along CAMPUS_WALLLINE)
const wallZ = (x) => {
  const w = CAMPUS_WALLLINE;
  for (let i = 0; i < w.length - 2; i += 2) if (x <= w[i + 2] || i === w.length - 4) return w[i + 1] + ((w[i + 3] - w[i + 1]) * (x - w[i])) / (w[i + 2] - w[i] || 1);
  return 0;
};
// Gates: centre on the wall line, rot turns the gate's +z (street side) to face out. Golden Gate (Swarna Dwar) where the service road
// 202920188 meets the east boundary on Yashwant Niwas Road (OSM gate 2128649198 is its barrier, 5 m inside); main gate on Park Road at
// the vehicle gate 2128648830 (x); the foot gate 2128648864 in front of the main block; vehicle gates 2128648885 (west) and
// 2110355255 / 2110355313 (east boundary).
const edgeRot = (ax, az, bx, bz) => {
  // rot for a gate on edge a->b whose +z points away from the campus centre (x 40, z -120)
  const ux = bx - ax, uz = bz - az, l = Math.hypot(ux, uz);
  let nx = uz / l, nz = -ux / l;
  if (nx * ((ax + bx) / 2 - 40) + nz * ((az + bz) / 2 + 120) < 0) [nx, nz] = [-nx, -nz];
  return Math.atan2(nx, nz);
};
const onEdge = (z, ax, az, bx, bz) => [ax + ((bx - ax) * (z - az)) / (bz - az), z];
const wallRot = (x) => edgeRot(x - 5, wallZ(x - 5), x + 5, wallZ(x + 5));
const GOLD_AT = onEdge(-121.3, 283.4, -93.2, 291.1, -205.4);
export const CAMPUS_GATES = [
  { id: "golden", x: GOLD_AT[0], z: GOLD_AT[1], rot: edgeRot(283.4, -93.2, 291.1, -205.4), hw: 6.3, add: addGoldenGate },
  { id: "main", x: 150.3, z: wallZ(150.3), rot: wallRot(150.3), hw: 7.5, add: addMainGate },
  { id: "foot", x: -0.1, z: wallZ(-0.1), rot: wallRot(-0.1), hw: 1.85, add: (B) => addSideGate(B, 2.2) },
  { id: "west", x: -151.2, z: wallZ(-151.2), rot: wallRot(-151.2), hw: 4.2, add: (B) => addSideGate(B, 6) },
  { id: "east1", x: 283.4, z: -93.2, rot: edgeRot(272.9, 59.5, 291.1, -205.4), hw: 4.2, add: (B) => addSideGate(B, 6) },
  { id: "east2", x: 291.4, z: -209.8, rot: edgeRot(291.1, -205.4, 299.8, -296.5), hw: 4.2, add: (B) => addSideGate(B, 6) },
];
export const CAMPUS_GATE = CAMPUS_GATES[1];

const rnd = (a, b = 0) => {
  const s = Math.sin(a * 12.9898 + b * 78.233 + 0.5) * 43758.5453;
  return s - Math.floor(s);
};

// style and floors per block (way id); everything else by floor area
const SPEC = {
  201078600: { s: "m", f: 4 },
  201078621: { s: "m", f: 5 },
  661911807: { s: "c", f: 3 },
  201078611: { s: "c", f: 2 },
  201078625: { s: "hall", h: 9 },
  201078631: { s: "shed", h: 7 },
  201078603: { s: "shed", h: 5 },
  201078620: { s: "shed", h: 6 },
  201078602: { s: "c", f: 2 },
  201078615: { s: "c", f: 2 },
  201078618: { s: "c", f: 2 },
};

const area = (p) => {
  let a = 0;
  for (let i = 0; i < p.length; i += 2) {
    const j = (i + 2) % p.length;
    a += p[i] * p[j + 1] - p[j] * p[i + 1];
  }
  return a / 2;
};
const pairs = (p) => Array.from({ length: p.length / 2 }, (_, i) => [p[2 * i], p[2 * i + 1]]);
const inPoly = (x, z, p) => {
  let r = false;
  for (let i = 0, j = p.length - 2; i < p.length; j = i, i += 2) {
    const xi = p[i], zi = p[i + 1], xj = p[j], zj = p[j + 1];
    if (zi > z !== zj > z && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) r = !r;
  }
  return r;
};
const segDist = (x, z, ax, az, bx, bz) => {
  const dx = bx - ax, dz = bz - az;
  const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1)));
  return Math.hypot(x - (ax + t * dx), z - (az + t * dz));
};
const polyDist = (x, z, p, closed = true) => {
  let d = Infinity;
  const n = p.length / 2;
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const j = (i + 1) % n;
    d = Math.min(d, segDist(x, z, p[2 * i], p[2 * i + 1], p[2 * j], p[2 * j + 1]));
  }
  return d;
};

export function addCampus(B) {
  const { tri, quad, box, latheCap } = B;
  const blocks = CAMPUS_BUILDINGS.map(([id, p]) => {
    const a = area(p);
    const sp = SPEC[id] ?? {};
    const m2 = Math.abs(a);
    const f = sp.f ?? (m2 < 200 ? 1 : m2 < 420 ? 2 : 3);
    const h = sp.h ?? f * FLOOR + 0.3;
    return { id, p, ccw: a > 0, s: sp.s ?? "c", f: sp.h ? 1 : f, h };
  });

  // ---- one block ----
  const roofCap = (p, y, hex) => {
    const pts = pairs(p).map((q) => new Vector2(q[0], q[1]));
    const tris = ShapeUtils.triangulateShape(pts, []);
    for (const [i, j, k] of tris) tri([pts[i].x, y, pts[i].y], [pts[j].x, y, pts[j].y], [pts[k].x, y, pts[k].y], rgb(hex), { n: [0, 1, 0] });
  };
  // quad on the wall plane of an edge: s0..s1 along the edge from a, y0..y1 up, off out along the normal
  const wall = (E, s0, s1, y0, y1, off, hex, k = 1) =>
    quad(
      [E.ax + E.ux * s0 + E.nx * off, y0, E.az + E.uz * s0 + E.nz * off],
      [E.ax + E.ux * s1 + E.nx * off, y0, E.az + E.uz * s1 + E.nz * off],
      [E.ax + E.ux * s1 + E.nx * off, y1, E.az + E.uz * s1 + E.nz * off],
      [E.ax + E.ux * s0 + E.nx * off, y1, E.az + E.uz * s0 + E.nz * off],
      rgb(hex, k),
      { n: [E.nx, 0, E.nz] },
    );

  function block(b) {
    const n = b.p.length / 2;
    const modern = b.s === "m";
    const shed = b.s === "shed";
    const hall = b.s === "hall";
    const g = shed || hall ? b.h : FLOOR + 0.3;
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      const ax = b.p[2 * i], az = b.p[2 * i + 1], bx = b.p[2 * j], bz = b.p[2 * j + 1];
      const len = Math.hypot(bx - ax, bz - az);
      if (len < 0.5) continue;
      const ux = (bx - ax) / len, uz = (bz - az) / len;
      const sgn = b.ccw ? 1 : -1;
      const E = { ax, az, ux, uz, nx: uz * sgn, nz: -ux * sgn };
      const lower = modern ? WHITE : shed ? SHED : KHAKI;
      const upper = modern ? WHITE : shed ? SHED : CREAM;
      wall(E, 0, len, 0, Math.min(g, b.h), 0, lower);
      if (!shed && !hall && b.h > g) wall(E, 0, len, g, b.h, 0, upper);
      if (hall) wall(E, 0, len, 0, b.h, 0, CREAM);
      // parapet and the storey bands
      wall(E, 0, len, b.h, b.h + 0.5, 0.03, modern ? WHITE : shed ? TIN : SLAB);
      if (!shed) {
        wall(E, 0, len, b.h - 0.2, b.h + 0.5, 0.07, modern ? BLUE : FIN, 0.95);
        for (let f = 1; f < b.f; f++) wall(E, 0, len, f * FLOOR + 0.1, f * FLOOR + 0.4, 0.06, modern ? YELLOW : BAND);
      }
      if (len < 4.5 || shed) {
        if (shed && len > 6) {
          // clerestory strip under the eaves
          wall(E, 1, len - 1, b.h - 1.5, b.h - 0.6, 0.04, GLASS);
        }
        continue;
      }
      const bays = Math.max(1, Math.floor((len - 1.2) / 3.4));
      const pitch = (len - 1.2) / bays;
      for (let k = 0; k < bays; k++) {
        const c = 0.6 + (k + 0.5) * pitch;
        for (let f = 0; f < b.f; f++) {
          const y0 = f * FLOOR + 0.3 + 0.9;
          if (modern) {
            wall(E, c - pitch / 2 + 0.2, c + pitch / 2 - 0.2, y0 - 0.1, y0 + 1.5, 0.05, BLUE);
            if ((k + f) % 3 === 0) wall(E, c - pitch / 2 + 0.2, c + pitch / 2 - 0.2, y0 + 1.6, y0 + 2.2, 0.05, YELLOW);
          } else if (hall) {
            if (f === 0) wall(E, c - 0.9, c + 0.9, 5.4, 7.6, 0.05, GLASS);
          } else if (f === 0) {
            wall(E, c - 0.65, c + 0.65, y0, y0 + 1.9, 0.04, WOOD);
          } else {
            wall(E, c - 0.75, c + 0.75, y0, y0 + 1.45, 0.04, GLASS);
          }
        }
        if (!modern && !hall && k > 0) wall(E, c - pitch / 2 - 0.2, c - pitch / 2 + 0.2, g, b.h, 0.06, FIN);
      }
      if (!modern && !hall) wall(E, 0, 0.7, 0.3, b.h, 0.06, FIN);
    }
    roofCap(b.p, b.h + 0.5, shed ? TIN : modern ? 0xcfcdc6 : 0xb4ab98);
  }
  for (const b of blocks) block(b);

  // ---- free-ground helpers ----
  const bPolys = blocks.map((b) => b.p);
  const mainBox = [-18.5, -17, 29, 11];
  const dBuild = (x, z) => {
    let d = Infinity;
    for (const p of bPolys) {
      if (inPoly(x, z, p)) return -1;
      d = Math.min(d, polyDist(x, z, p));
    }
    if (x > mainBox[0] && x < mainBox[2] && z > mainBox[1] && z < mainBox[3]) return -1;
    return Math.min(d, Math.max(0, Math.max(mainBox[0] - x, x - mainBox[2], mainBox[1] - z, z - mainBox[3])));
  };
  const dRoad = (x, z) => {
    let d = Infinity;
    for (const r of CAMPUS_ROADS) d = Math.min(d, polyDist(x, z, r, false));
    return d;
  };
  const free = (x, z, pad) => dBuild(x, z) > pad && dRoad(x, z) > pad + 2 && inPoly(x, z, CAMPUS_BOUNDARY) && polyDist(x, z, CAMPUS_BOUNDARY) > 3;

  // lawns and trees: 6 m cells, kept clear of roads and walls, only near the blocks
  const CELL = 6;
  let trees = 0;
  // lawn cells of one shade are merged into strips along z (one quad per run)
  for (let x = -20; x < 330; x += CELL) {
    let run = null;
    const flush = () => {
      if (run) quad([x, 0.04, run.z0], [x + CELL, 0.04, run.z0], [x + CELL, 0.04, run.z1], [x, 0.04, run.z1], rgb(run.hex), { n: [0, 1, 0] });
      run = null;
    };
    for (let z = -330; z < 330; z += CELL) {
      const cx = x + CELL / 2, cz = z + CELL / 2;
      const ok = free(cx, cz, 3.2) && cz <= wallZ(cx) - 3;
      const near = ok ? dBuild(cx, cz) : Infinity;
      const r = rnd(cx, cz);
      if (!ok || near > 34 || r <= 0.04) {
        flush();
        continue;
      }
      const hex = r > 0.6 ? LAWN : LAWN_D;
      if (run && run.hex === hex && run.z1 === z) run.z1 = z + CELL;
      else {
        flush();
        run = { hex, z0: z, z1: z + CELL };
      }
      if (trees < 90 && rnd(cz, cx) < 0.05 && near > 5) {
        const s = 0.9 + rnd(cx + 1, cz) * 0.7;
        const tx = cx + (rnd(cx, 3) - 0.5) * 3, tz = cz + (rnd(cz, 5) - 0.5) * 3;
        box(tx - 0.18, tx + 0.18, 0, 2.2 * s, tz - 0.18, tz + 0.18, TRUNK, 0, false);
        latheCap(tx, 1.6 * s, tz, [[0, 0], [1.9 * s, 0.5 * s], [2.4 * s, 1.9 * s], [1.6 * s, 3.4 * s], [0, 4.2 * s]], LEAF[trees % 3], 6);
        trees++;
      }
    }
    flush();
  }
  // gate avenue: a tree each side every 14 m along the entrance road (world 1830, -661 to 1835, -757)
  for (let k = 0; k < 6; k++) {
    for (const side of [-7.5, 7.5]) {
      const tx = CAMPUS_GATE.x + side + k * 0.05, tz = CAMPUS_GATE.z - 12 - k * 14;
      box(tx - 0.2, tx + 0.2, 0, 2.6, tz - 0.2, tz + 0.2, TRUNK, 0, false);
      latheCap(tx, 1.9, tz, [[0, 0], [2.2, 0.6], [2.8, 2.2], [1.9, 3.8], [0, 4.6]], LEAF[k % 3], 6);
    }
  }

  // parking pads: the nearest free 26 x 9 m rectangle to a target point, white bay lines and a row of two-wheelers
  const pad = (tx, tz) => {
    let best = null;
    for (let r = 0; r < 70 && !best; r += 4) {
      for (let a = 0; a < 12 && !best; a++) {
        const x = tx + Math.cos((a / 12) * 6.283) * r, z = tz + Math.sin((a / 12) * 6.283) * r;
        let ok = true;
        for (const [dx, dz] of [[-13, -4.5], [13, -4.5], [-13, 4.5], [13, 4.5], [0, 0]]) if (!free(x + dx, z + dz, 1.5)) ok = false;
        if (ok) best = [x, z];
      }
    }
    if (!best) return;
    const [x, z] = best;
    box(x - 13, x + 13, 0, 0.05, z - 4.5, z + 4.5, PAD);
    for (let k = 0; k <= 13; k++) box(x - 13 + k * 2, x - 12.94 + k * 2, 0.05, 0.07, z - 3.6, z + 0.4, LINE);
    for (let k = 0; k < 11; k++) if (rnd(x + k, z) > 0.25) box(x - 12.4 + k * 2, x - 11.4 + k * 2, 0.07, 0.95, z - 2.2, z - 1.6, k % 2 ? BIKE : 0x8a2f2a);
  };
  pad(135, 30);
  pad(190, -60);

  // boundary wall (plain, 2.2 m) with a terracotta cap; pillars every 9 m on the Race Course Road side; a gap at the gate
  const bp = CAMPUS_BOUNDARY;
  const nb = bp.length / 2;
  const segs = [];
  for (let i = 0; i < nb; i++) {
    const j = (i + 1) % nb;
    if (Math.min(bp[2 * i + 1], bp[2 * j + 1]) > 50) continue;
    segs.push([bp[2 * i], bp[2 * i + 1], bp[2 * j], bp[2 * j + 1], false]);
  }
  for (let i = 0; i < CAMPUS_WALLLINE.length - 2; i += 2) segs.push([CAMPUS_WALLLINE[i], CAMPUS_WALLLINE[i + 1], CAMPUS_WALLLINE[i + 2], CAMPUS_WALLLINE[i + 3], true]);
  for (const [ax, az, bx, bz, front] of segs) {
    const len = Math.hypot(bx - ax, bz - az);
    if (len < 1) continue;
    const ux = (bx - ax) / len, uz = (bz - az) / len;
    const cuts = [];
    for (const g of CAMPUS_GATES) {
      if (segDist(g.x, g.z, ax, az, bx, bz) > 1.5) continue;
      const gt = (g.x - ax) * ux + (g.z - az) * uz;
      cuts.push([Math.max(0, gt - g.hw), Math.min(len, gt + g.hw)]);
    }
    cuts.sort((a, b) => a[0] - b[0]);
    const spans = [];
    let s = 0;
    for (const [c0, c1] of cuts) {
      if (c0 > s) spans.push([s, c0]);
      s = c1;
    }
    if (s < len) spans.push([s, len]);
    for (const [s0, s1] of spans) {
      // a wall as a thin prism along the edge (rotated box): two faces and the cap
      const w = 0.2;
      const px = -uz * w, pz = ux * w;
      const P = (s_, o) => [ax + ux * s_ + px * o, az + uz * s_ + pz * o];
      for (const [h0, h1, hex, o, k] of [[0, 2.2, CREAM, 1, 1], [2.2, 2.45, FIN, 1.25, 1]]) {
        const A0 = P(s0, o), A1 = P(s1, o), B0 = P(s0, -o), B1 = P(s1, -o);
        quad([A0[0], h0, A0[1]], [A1[0], h0, A1[1]], [A1[0], h1, A1[1]], [A0[0], h1, A0[1]], rgb(hex, k), { n: [px, 0, pz] });
        quad([B0[0], h0, B0[1]], [B1[0], h0, B1[1]], [B1[0], h1, B1[1]], [B0[0], h1, B0[1]], rgb(hex, 0.9), { n: [-px, 0, -pz] });
        if (h0 > 2) quad([A0[0], h1, A0[1]], [A1[0], h1, A1[1]], [B1[0], h1, B1[1]], [B0[0], h1, B0[1]], rgb(hex), { n: [0, 1, 0] });
      }
      if (front) {
        for (let q = Math.ceil(s0 / 9) * 9; q < s1; q += 9) {
          const c = P(q, 0);
          box(c[0] - 0.3, c[0] + 0.3, 0, 2.7, c[1] - 0.3, c[1] + 0.3, CREAM);
          box(c[0] - 0.4, c[0] + 0.4, 2.7, 2.85, c[1] - 0.4, c[1] + 0.4, FIN);
        }
      }
    }
  }

  // the gates, each in its own frame
  for (const g of CAMPUS_GATES) B.withM(place(g.x, 0, g.z, g.rot), () => g.add(B));
  return { blocks: blocks.length, trees };
}

// footprints for the wiring note: every block as [x0, x1, z0, z1] (bounding boxes, for solids)
export const campusSolids = () =>
  CAMPUS_BUILDINGS.map(([, p]) => {
    const xs = p.filter((_, i) => i % 2 === 0);
    const zs = p.filter((_, i) => i % 2 === 1);
    return [Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs)];
  });
