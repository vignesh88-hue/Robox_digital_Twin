// The track: a closed loop of line on a floor. Units are mm, x goes right, y goes DOWN
// (same as the screen). Nothing here knows about the robot, the game rules or the page.

const SPACING = 3; // mm between points on the centre line

export const FIRST_TRACK = {
  name: "Garage loop",
  width: 2400,
  height: 1600,
  lineWidth: 19,
  // Corners in driving order (clockwise). r is the curve radius: big = gentle, small = sharp.
  corners: [
    { x: 250, y: 250, r: 200 },
    { x: 2150, y: 250, r: 350 },
    { x: 2150, y: 850, r: 70 },
    { x: 1650, y: 850, r: 70 },
    { x: 1650, y: 1350, r: 180 },
    { x: 1050, y: 1350, r: 90 },
    { x: 900, y: 700, r: 100 },
    { x: 600, y: 1300, r: 80 },
    { x: 250, y: 1200, r: 160 },
  ],
  start: { x: 700, y: 250 }, // moved to the nearest point on the line
};

export class LineTrack {
  constructor({ name, width, height, lineWidth, corners, start }) {
    Object.assign(this, { name, width, height, lineWidth });
    const { points, length } = resampleLoop(roundCorners(corners), SPACING);
    this.length = length;
    this.step = length / points.length;
    let first = 0;
    points.forEach((p, i) => {
      if (dist(p, start) < dist(points[first], start)) first = i;
    });
    this.points = [...points.slice(first), ...points.slice(0, first)];
  }

  /** Point and heading (radians, clockwise from +x) at distance s along the line. */
  poseAt(s) {
    const n = this.points.length;
    const i = mod(Math.round(s / this.step), n);
    const a = this.points[i];
    const b = this.points[(i + 1) % n];
    return { x: a.x, y: a.y, heading: Math.atan2(b.y - a.y, b.x - a.x) };
  }

  /** How much of a round spot is on black: 0 = all floor, 1 = all line. */
  darkness(x, y, radius) {
    const half = this.lineWidth / 2;
    const centre = this.#nearest(x, y, 0, this.points.length).distance;
    if (centre >= half + radius) return 0;
    if (centre <= half - radius) return 1;
    let dark = 0;
    for (const [dx, dy] of SPOT) {
      if (this.#nearest(x + dx * radius, y + dy * radius, 0, this.points.length).distance <= half) dark++;
    }
    return dark / SPOT.length;
  }

  /** Nearest place on the line, looking only within `window` mm (along the line) of `s`. */
  project(x, y, s, window) {
    const reach = Math.ceil(window / this.step);
    const from = Math.round(s / this.step) - reach;
    const hit = this.#nearest(x, y, from, 2 * reach + 1);
    return { s: hit.index * this.step, distance: hit.distance };
  }

  // Checks `count` segments from index `from`. The returned index is fractional and not wrapped.
  #nearest(x, y, from, count) {
    const pts = this.points;
    const n = pts.length;
    let best = Infinity;
    let index = from;
    for (let k = from; k < from + count; k++) {
      const i = mod(k, n);
      const a = pts[i];
      const b = pts[i + 1 === n ? 0 : i + 1];
      const ex = b.x - a.x, ey = b.y - a.y;
      const px = x - a.x, py = y - a.y;
      const t = Math.max(0, Math.min(1, (px * ex + py * ey) / (ex * ex + ey * ey)));
      const qx = px - t * ex, qy = py - t * ey;
      const d = qx * qx + qy * qy;
      if (d < best) { best = d; index = k + t; }
    }
    return { index, distance: Math.sqrt(best) };
  }
}

// Sample points inside a circle of radius 1, the same on both sides so that a centred robot
// reads the same left and right.
const SPOT = [];
for (let i = -4; i <= 4; i++) {
  for (let j = -4; j <= 4; j++) {
    if (Math.hypot(i, j) <= 4.5) SPOT.push([i / 4.5, j / 4.5]);
  }
}

function roundCorners(corners) {
  const n = corners.length;
  const cut = corners.map((p, i) => {
    const u = unit(corners[mod(i - 1, n)], p);
    const v = unit(p, corners[(i + 1) % n]);
    const turn = Math.atan2(u.x * v.y - u.y * v.x, u.x * v.x + u.y * v.y);
    return { p, u, turn, tangent: p.r * Math.tan(Math.abs(turn) / 2) };
  });
  const out = [];
  cut.forEach(({ p, u, turn, tangent }, i) => {
    const next = cut[(i + 1) % n];
    if (tangent + next.tangent > dist(p, next.p)) {
      throw new Error(`Track corners ${i + 1} and ${((i + 1) % n) + 1} are too close for their radius`);
    }
    const side = Math.sign(turn);
    const sx = p.x - u.x * tangent, sy = p.y - u.y * tangent;
    const cx = sx - u.y * side * p.r, cy = sy + u.x * side * p.r;
    const steps = Math.max(2, Math.ceil((Math.abs(turn) * p.r) / 2));
    for (let k = 0; k <= steps; k++) {
      const a = (turn * k) / steps;
      const rx = sx - cx, ry = sy - cy;
      out.push({
        x: cx + rx * Math.cos(a) - ry * Math.sin(a),
        y: cy + rx * Math.sin(a) + ry * Math.cos(a),
      });
    }
  });
  return out;
}

function resampleLoop(loop, spacing) {
  const gaps = loop.map((p, i) => dist(p, loop[(i + 1) % loop.length]));
  const length = gaps.reduce((a, b) => a + b, 0);
  const count = Math.round(length / spacing);
  const points = [];
  let i = 0, passed = 0;
  for (let k = 0; k < count; k++) {
    const target = (k * length) / count;
    while (i < loop.length - 1 && passed + gaps[i] < target) passed += gaps[i++];
    const a = loop[i], b = loop[(i + 1) % loop.length];
    const t = gaps[i] ? (target - passed) / gaps[i] : 0;
    points.push({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
  }
  return { points, length };
}

const mod = (a, n) => ((a % n) + n) % n;
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
function unit(a, b) {
  const d = dist(a, b);
  return { x: (b.x - a.x) / d, y: (b.y - a.y) / d };
}
