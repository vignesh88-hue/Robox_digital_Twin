// The robot: its size, how its motors move it, and what its sensors see.
// Units are mm, seconds and radians. Heading is clockwise from +x because y goes down.

export const FIRST_ROBOT = {
  trackWidth: 150,
  wheelDiameter: 74,
  motorRpm: 140, // wheel speed at full power
  motorLag: 0.06, // seconds for a motor to get about 63% of the way to a new speed
  // forward = ahead of the axle, side = to the right of the middle
  sensors: {
    left_ir: { forward: 70, side: -11, spot: 5 },
    right_ir: { forward: 70, side: 11, spot: 5 },
  },
};

export class Robot {
  constructor(spec) {
    this.spec = spec;
    this.maxSpeed = (Math.PI * spec.wheelDiameter * spec.motorRpm) / 60;
    this.place({ x: 0, y: 0, heading: 0 });
  }

  /** Put the robot somewhere, standing still. x and y are the middle of the axle. */
  place({ x, y, heading }) {
    Object.assign(this, { x, y, heading, leftPower: 0, rightPower: 0, leftSpeed: 0, rightSpeed: 0 });
  }

  drive(left, right) {
    this.leftPower = left;
    this.rightPower = right;
  }

  move(dt) {
    const blend = 1 - Math.exp(-dt / this.spec.motorLag);
    this.leftSpeed += (this.leftPower * this.maxSpeed - this.leftSpeed) * blend;
    this.rightSpeed += (this.rightPower * this.maxSpeed - this.rightSpeed) * blend;
    const forward = ((this.leftSpeed + this.rightSpeed) / 2) * dt;
    const turn = ((this.leftSpeed - this.rightSpeed) / this.spec.trackWidth) * dt;
    const middle = this.heading + turn / 2;
    this.x += forward * Math.cos(middle);
    this.y += forward * Math.sin(middle);
    this.heading += turn;
  }

  /** Where a point fixed to the robot is on the floor. */
  pointAt(forward, side) {
    const c = Math.cos(this.heading), s = Math.sin(this.heading);
    return { x: this.x + forward * c - side * s, y: this.y + forward * s + side * c };
  }

  readSensors(track) {
    const readings = {};
    for (const [name, sensor] of Object.entries(this.spec.sensors)) {
      const p = this.pointAt(sensor.forward, sensor.side);
      readings[name] = track.darkness(p.x, p.y, sensor.spot);
    }
    return readings;
  }
}
