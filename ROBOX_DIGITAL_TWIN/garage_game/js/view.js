// Draws the game on a canvas. Reads the game, never changes it.

const COLOURS = {
  floor: "#eceee8", grid: "#dfe2da", line: "#15181a", trail: "#e8542f",
  body: "#1f7a8c", wheel: "#24292c", board: "#dfeef0", sensorOff: "#ffffff", start: "#7b8580",
};

export class FieldView {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d");
  }

  draw(game) {
    const { canvas, ctx } = this;
    const { track, robot, trail } = game;
    const ratio = window.devicePixelRatio || 1;
    const w = Math.round(canvas.clientWidth * ratio);
    const h = Math.round(canvas.clientHeight * ratio);
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    const scale = Math.min(w / track.width, h / track.height);

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = COLOURS.floor;
    ctx.fillRect(0, 0, w, h);
    ctx.setTransform(scale, 0, 0, scale, (w - track.width * scale) / 2, (h - track.height * scale) / 2);

    this.#floor(track);
    this.#start(track);
    ctx.lineJoin = "round";
    this.#path(track.points, true, COLOURS.line, track.lineWidth);
    this.#path(trail, false, COLOURS.trail, 6);
    this.#robot(robot, game.readings);
  }

  #floor(track) {
    const { ctx } = this;
    ctx.strokeStyle = COLOURS.grid;
    ctx.lineWidth = 3;
    ctx.beginPath();
    for (let x = 400; x < track.width; x += 400) { ctx.moveTo(x, 0); ctx.lineTo(x, track.height); }
    for (let y = 400; y < track.height; y += 400) { ctx.moveTo(0, y); ctx.lineTo(track.width, y); }
    ctx.stroke();
  }

  // Start marks beside the line, with an arrow for the driving direction. Sensors ignore them.
  #start(track) {
    const { ctx } = this;
    const p = track.poseAt(0);
    ctx.save();
    ctx.translate(p.x, p.y);
    ctx.rotate(p.heading);
    ctx.fillStyle = COLOURS.start;
    ctx.fillRect(-5, -100, 10, 75);
    ctx.fillRect(-5, 25, 10, 75);
    ctx.beginPath();
    ctx.moveTo(30, -95); ctx.lineTo(85, -70); ctx.lineTo(30, -45);
    ctx.fill();
    ctx.restore();
  }

  #path(points, closed, colour, width) {
    const { ctx } = this;
    ctx.beginPath();
    for (const p of points) ctx.lineTo(p.x, p.y);
    if (closed) ctx.closePath();
    ctx.strokeStyle = colour;
    ctx.lineWidth = width;
    ctx.stroke();
  }

  #robot(robot, readings) {
    const { ctx } = this;
    const { trackWidth, wheelDiameter, sensors } = robot.spec;
    const half = trackWidth / 2;
    ctx.save();
    ctx.translate(robot.x, robot.y);
    ctx.rotate(robot.heading);
    ctx.fillStyle = COLOURS.wheel;
    for (const side of [-half, half]) {
      ctx.beginPath();
      ctx.roundRect(-wheelDiameter / 2, side - 13, wheelDiameter, 26, 8);
      ctx.fill();
    }
    ctx.globalAlpha = 0.9;
    ctx.fillStyle = COLOURS.body;
    ctx.beginPath();
    ctx.roundRect(-75, -half + 18, 120, trackWidth - 36, 18);
    ctx.fill();
    ctx.globalAlpha = 1;
    ctx.fillStyle = COLOURS.board;
    ctx.beginPath();
    ctx.moveTo(-15, -24); ctx.lineTo(25, 0); ctx.lineTo(-15, 24);
    ctx.fill();
    ctx.strokeStyle = COLOURS.body;
    ctx.lineWidth = 6;
    for (const [name, s] of Object.entries(sensors)) {
      ctx.beginPath();
      ctx.moveTo(45, s.side); ctx.lineTo(s.forward - 8, s.side);
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(s.forward, s.side, 9, 0, 2 * Math.PI);
      ctx.fillStyle = COLOURS.sensorOff;
      ctx.fill();
      ctx.globalAlpha = readings[name];
      ctx.fillStyle = COLOURS.trail;
      ctx.fill();
      ctx.globalAlpha = 1;
      ctx.save();
      ctx.lineWidth = 3;
      ctx.stroke();
      ctx.restore();
    }
    ctx.restore();
  }
}
