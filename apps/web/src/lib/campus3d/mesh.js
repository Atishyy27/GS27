import { LatheGeometry, Matrix4, Vector2, Vector3 } from "three";

export const rgb = (hex, k = 1) => [
  Math.min(255, Math.round(((hex >> 16) & 255) * k)),
  Math.min(255, Math.round(((hex >> 8) & 255) * k)),
  Math.min(255, Math.round((hex & 255) * k)),
];

export const place = (x, y, z, rotY = 0) =>
  new Matrix4().makeTranslation(x, y, z).multiply(new Matrix4().makeRotationY(rotY));

const rowTint = (r) => 1 + (((r * 7919) % 5) - 2) * 0.025;
const centroid = (poly) => [
  poly.reduce((s, p) => s + p[0], 0) / poly.length,
  poly.reduce((s, p) => s + p[1], 0) / poly.length,
];

// pointed arch outline (x,y), bottom-left to bottom-right; each arc has k segments
export function archOutline(w, h, spring, k) {
  const a = h - spring;
  const c = (a * a - (w * w) / 4) / w;
  const r = c + w / 2;
  const a1 = Math.atan2(a, -c);
  const left = [];
  for (let j = 1; j < k; j++) {
    const t = Math.PI + ((a1 - Math.PI) * j) / k;
    left.push([c + r * Math.cos(t), spring + r * Math.sin(t)]);
  }
  const right = left.map((p) => [-p[0], p[1]]).reverse();
  return [[-w / 2, 0], [-w / 2, spring], ...left, [0, h], ...right, [w / 2, spring], [w / 2, 0]];
}

// multifoil arch: pointed arch with `lobes` scallops per side, cusps pushed inward by amp
export function cuspOutline(w, h, spring, lobes, amp) {
  const k = lobes * 3;
  const o = archOutline(w, h, spring, k);
  const mid = (o.length - 1) / 2;
  const cy = spring * 0.7;
  return o.map((p, i) => {
    if (i < 2 || i > o.length - 3 || i === mid) return p;
    const t = i < mid ? (i - 1) / k : (o.length - 2 - i) / k;
    const inset = amp * (1 - Math.abs(Math.sin(lobes * Math.PI * Math.min(1, t))));
    const dx = -p[0];
    const dy = cy - p[1];
    const l = Math.hypot(dx, dy) || 1;
    return [p[0] + (dx / l) * inset, p[1] + (dy / l) * inset];
  });
}

export const lift = (pts, z) => pts.map((p) => [p[0], p[1], z]);
export const scaleAbout = (pts, cy, sx, sy, minY = -1e9) =>
  pts.map((p) => [p[0] * sx, Math.max(minY, cy + (p[1] - cy) * sy)]);

export function createMesh() {
  const pos = [];
  const nor = [];
  const col = [];
  let M = new Matrix4();
  const P = (p) => new Vector3(p[0], p[1], p[2]).applyMatrix4(M);
  const D = (d) => new Vector3(d[0], d[1], d[2]).transformDirection(M);

  // hint: { n } outward normal, or { c, s } away from (s=1) / toward (s=-1) a centre
  function tri(a, b, c, color, hint) {
    const A = P(a);
    const B = P(b);
    const C = P(c);
    const n = new Vector3().crossVectors(B.clone().sub(A), C.clone().sub(A));
    if (n.length() < 1e-7) return;
    const h = hint.n
      ? D(hint.n)
      : A.clone().add(B).add(C).multiplyScalar(1 / 3).sub(P(hint.c)).multiplyScalar(hint.s);
    const flip = n.dot(h) < 0;
    const v = flip ? [A, C, B] : [A, B, C];
    n.normalize();
    if (flip) n.negate();
    for (const p of v) {
      pos.push(p.x, p.y, p.z);
      nor.push(n.x, n.y, n.z);
      col.push(color[0], color[1], color[2]);
    }
  }
  const quad = (a, b, c, d, color, hint) => {
    tri(a, b, c, color, hint);
    tri(a, c, d, color, hint);
  };
  // nested transforms compose (child matrix applies inside the parent's)
  function withM(m, fn) {
    const prev = M;
    M = prev.clone().multiply(m);
    fn();
    M = prev;
  }

  function box(x0, x1, y0, y1, z0, z1, hex, rows = 0, bottom = true) {
    const nr = rows ? Math.max(1, Math.round((y1 - y0) / rows)) : 1;
    const faces = [
      [x0, z1, x1, z1, [0, 0, 1]],
      [x0, z0, x1, z0, [0, 0, -1]],
      [x1, z0, x1, z1, [1, 0, 0]],
      [x0, z0, x0, z1, [-1, 0, 0]],
    ];
    for (const [ax, az, bx, bz, n] of faces) {
      for (let r = 0; r < nr; r++) {
        const ya = y0 + ((y1 - y0) * r) / nr;
        const yb = y0 + ((y1 - y0) * (r + 1)) / nr;
        const c = rgb(hex, rows ? rowTint(r + Math.round(ax + az)) : 1);
        quad([ax, ya, az], [bx, ya, bz], [bx, yb, bz], [ax, yb, az], c, { n });
      }
    }
    const cc = rgb(hex);
    quad([x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1], cc, { n: [0, 1, 0] });
    if (bottom) quad([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], cc, { n: [0, -1, 0] });
  }

  // convex polygon in (x,z), extruded y0..y1
  function prism(poly, y0, y1, hex, rows = 0, bottom = false) {
    const cen = centroid(poly);
    const cc = [cen[0], 0, cen[1]];
    const nr = rows ? Math.max(1, Math.round((y1 - y0) / rows)) : 1;
    for (let i = 0; i < poly.length; i++) {
      const a = poly[i];
      const b = poly[(i + 1) % poly.length];
      for (let r = 0; r < nr; r++) {
        const ya = y0 + ((y1 - y0) * r) / nr;
        const yb = y0 + ((y1 - y0) * (r + 1)) / nr;
        const c = rgb(hex, rows ? rowTint(r + i * 3) : 1);
        quad([a[0], ya, a[1]], [b[0], ya, b[1]], [b[0], yb, b[1]], [a[0], yb, a[1]], c, { c: cc, s: 1 });
      }
    }
    const cap = rgb(hex);
    for (let i = 1; i < poly.length - 1; i++) {
      const t = [poly[0], poly[i], poly[i + 1]];
      tri([t[0][0], y1, t[0][1]], [t[1][0], y1, t[1][1]], [t[2][0], y1, t[2][1]], cap, { n: [0, 1, 0] });
      if (bottom) tri([t[0][0], y0, t[0][1]], [t[1][0], y0, t[1][1]], [t[2][0], y0, t[2][1]], cap, { n: [0, -1, 0] });
    }
  }

  function strip(A, B, color, hint, closed) {
    const n = A.length;
    for (let i = 0; i < (closed ? n : n - 1); i++) {
      const j = (i + 1) % n;
      quad(A[i], A[j], B[j], B[i], color, hint);
    }
  }

  function latheCap(x, y, z, profile, hex, seg = 10) {
    const g = new LatheGeometry(profile.map((p) => new Vector2(p[0], p[1])), seg).toNonIndexed();
    const c = rgb(hex);
    const p = g.attributes.position;
    const nn = g.attributes.normal;
    const m = M.clone().multiply(place(x, y, z));
    for (let i = 0; i < p.count; i++) {
      const v = new Vector3().fromBufferAttribute(p, i).applyMatrix4(m);
      const n = new Vector3().fromBufferAttribute(nn, i).transformDirection(m);
      pos.push(v.x, v.y, v.z);
      nor.push(n.x, n.y, n.z);
      col.push(c[0], c[1], c[2]);
    }
  }

  // ribbed spire: star rings (even vertices pushed out by `rib`); profile = [radius, y] bottom to top
  function ribbed(x, y, z, profile, sides, rib, hexRib, hexFace) {
    const n = sides * 2;
    const ring = (r, i, yy) => {
      const a = (i / n) * Math.PI * 2;
      const rr = i % 2 === 0 ? r * (1 + rib) : r;
      return [x + Math.cos(a) * rr, yy, z + Math.sin(a) * rr];
    };
    for (let s = 0; s < profile.length - 1; s++) {
      const [r0, y0] = profile[s];
      const [r1, y1] = profile[s + 1];
      const cc = [x, y + (y0 + y1) / 2, z];
      for (let i = 0; i < n; i++) {
        const j = (i + 1) % n;
        const a = ring(r0, i, y + y0);
        const b = ring(r0, j, y + y0);
        const c = ring(r1, j, y + y1);
        const d = ring(r1, i, y + y1);
        const color = rgb(i % 4 < 2 ? hexRib : hexFace, 1);
        if (r1 < 1e-4) tri(a, b, [x, y + y1, z], color, { c: cc, s: 1 });
        else quad(a, b, c, d, color, { c: cc, s: 1 });
      }
    }
  }

  // flat panel with an arch opening: local x centred on 0, y from 0, front face z = t, back z = 0.
  // Spandrels fan from the top corners; the reveal closes the opening.
  function archPanel(pitch, h, spring, t, hex, open) {
    const n = open.length;
    const mid = (n - 1) / 2;
    const front = rgb(hex);
    const back = rgb(hex, 0.8);
    const cc = [0, h / 2, t / 2];
    const sides = [
      [-1, [[-pitch / 2, spring], ...open.slice(1, mid + 1)]],
      [1, [...open.slice(mid, n - 1), [pitch / 2, spring]]],
    ];
    for (const [sgn, chain] of sides) {
      const corner = [sgn * (pitch / 2), h];
      for (let i = 0; i < chain.length - 1; i++) {
        tri([...corner, t], [...chain[i], t], [...chain[i + 1], t], front, { n: [0, 0, 1] });
        tri([...corner, 0], [...chain[i], 0], [...chain[i + 1], 0], back, { n: [0, 0, -1] });
      }
    }
    strip(lift(open.slice(1, n - 1), 0), lift(open.slice(1, n - 1), t), rgb(hex, 0.7), { c: cc, s: -1 }, false);
  }

  return {
    tri, quad, withM, box, prism, strip, latheCap, ribbed, archPanel,
    reset() {
      pos.length = nor.length = col.length = 0;
      M = new Matrix4();
    },
    finish() {
      return {
        position: new Float32Array(pos),
        normal: new Float32Array(nor),
        color: new Uint8Array(col),
        tris: pos.length / 9,
      };
    },
  };
}
