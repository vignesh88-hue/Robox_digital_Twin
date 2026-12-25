// The rules: time, laps, and leaving the track. No page or Python code in here, so it can
// also run without a browser.

export const TICK = 1 / 50; // the player's step() runs once per tick
const PHYSICS_STEPS = 5; // small moves per tick
const OFF_TRACK_AFTER = 1.5; // seconds with the line out of reach of both sensors
const SEARCH = 120; // mm along the line to look for the robot, so shortcuts do not count
const TRAIL_GAP = 4; // mm
const TRAIL_MAX = 8000; // points

export class Game {
  constructor(track, robot) {
    this.track = track;
    this.robot = robot;
    const sensors = Object.values(robot.spec.sensors);
    this.sensorsForward = sensors[0].forward;
    this.lostDistance =
      track.lineWidth / 2 + Math.max(...sensors.map((s) => Math.abs(s.side) + s.spot));
    this.best = null;
    this.reset();
  }

  /** Back to the start. The best lap is kept. */
  reset() {
    const start = this.track.poseAt(0);
    this.robot.place({
      x: start.x - this.sensorsForward * Math.cos(start.heading),
      y: start.y - this.sensorsForward * Math.sin(start.heading),
      heading: start.heading,
    });
    this.ticks = 0;
    this.progress = 0; // mm driven along the line
    this.laps = [];
    this.lapStart = 0;
    this.lostTicks = 0;
    this.offTrack = false;
    this.trail = [{ x: this.robot.x, y: this.robot.y }];
    this.readings = this.robot.readSensors(this.track);
  }

  get time() {
    return this.ticks * TICK;
  }

  get lapTime() {
    return this.time - this.lapStart;
  }

  /** Move the world on by one tick, with whatever power the motors now have. */
  advance() {
    const { robot, track } = this;
    for (let i = 0; i < PHYSICS_STEPS; i++) robot.move(TICK / PHYSICS_STEPS);
    this.ticks++;
    this.readings = robot.readSensors(track);

    const last = this.trail[this.trail.length - 1];
    if (Math.hypot(robot.x - last.x, robot.y - last.y) >= TRAIL_GAP) {
      this.trail.push({ x: robot.x, y: robot.y });
      if (this.trail.length > TRAIL_MAX) this.trail.shift();
    }

    const nose = robot.pointAt(this.sensorsForward, 0);
    const place = track.project(nose.x, nose.y, this.progress, SEARCH);
    this.progress = place.s;
    this.lostTicks = place.distance > this.lostDistance ? this.lostTicks + 1 : 0;
    if (this.lostTicks * TICK >= OFF_TRACK_AFTER) this.offTrack = true;

    if (this.progress >= (this.laps.length + 1) * track.length) {
      const lap = this.lapTime;
      this.laps.push(lap);
      this.lapStart = this.time;
      if (this.best === null || lap < this.best) this.best = lap;
    }
  }
}
