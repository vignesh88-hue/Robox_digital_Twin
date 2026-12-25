// The page: buttons, editor, readings and the loop that joins the game to the player's code.
import { FIRST_TRACK, LineTrack } from "./track.js";
import { FIRST_ROBOT, Robot } from "./robot.js";
import { Game, TICK } from "./game.js";
import { FieldView } from "./view.js";
import { PythonRunner } from "./python_runner.js";

const $ = (id) => document.getElementById(id);
const MAX_CATCH_UP = 0.1; // seconds of game time to catch up after a slow frame
const PRINT_KEEP = 10000; // characters

const game = new Game(new LineTrack(FIRST_TRACK), new Robot(FIRST_ROBOT));
const view = new FieldView($("field"));
const python = new PythonRunner();

const editor = CodeMirror($("editor"), {
  mode: "python",
  lineNumbers: true,
  lineWrapping: true,
  indentUnit: 4,
  extraKeys: {
    Tab: (cm) => cm.execCommand(cm.somethingSelected() ? "indentMore" : "insertSoftTab"),
    "Shift-Tab": "indentLess",
  },
});
let errorLine = null;

// ---- Running ----

let run = null; // the current run: { driving, owed, busy }. Null when stopped.
let finished = false; // the last run ended by itself, so the next one begins at the start

function setStatus(text) {
  if ($("status").textContent !== text) $("status").textContent = text;
}

function setRun(value) {
  run = value;
  $("run").disabled = Boolean(run);
  $("stop").disabled = !run;
}

async function start() {
  if (finished) reset();
  clearMessages();
  const mine = { driving: false, owed: 0, busy: false };
  setRun(mine);
  setStatus("Starting");
  let reply;
  try {
    reply = await python.load(editor.getValue());
  } catch (error) {
    if (run === mine) {
      setRun(null);
      setStatus("Python did not load");
      showError(null, `Python could not be loaded. Check your internet connection and press Run again. (${error.message})`);
    }
    return;
  }
  if (run !== mine) return;
  if (!accept(reply)) return;
  mine.driving = true;
  setStatus("Running");
}

function halt(status) {
  setRun(null);
  game.robot.place(game.robot); // stand still, same place
  setStatus(status);
}

function stop() {
  python.abandon();
  halt("Stopped. Run carries on from here");
}

function reset() {
  finished = false;
  game.reset();
  $("banner").hidden = true;
}

function restart() {
  if (run) python.abandon();
  halt("Ready at the start");
  clearMessages();
  reset();
}

// Shows what came back from Python. False if it was an error, which ends the run.
function accept(reply) {
  if (reply.printed) print(reply.printed);
  if (!reply.error) return true;
  finished = true;
  halt("Stopped by an error");
  showError(reply.error.line, reply.error.message);
  return false;
}

// One step() per tick: sensors out, motor power back, then the world moves.
async function drive(mine) {
  mine.busy = true;
  while (run === mine && mine.owed >= TICK) {
    const reply = await python.step({ ...game.readings, time: game.time });
    if (run !== mine) return;
    if (!accept(reply)) return;
    game.robot.drive(...reply.power);
    game.advance();
    mine.owed -= TICK;
    if (game.offTrack) {
      finished = true;
      halt("Off track");
      $("banner").textContent = "Off track! The robot lost the line.";
      $("banner").hidden = false;
      return;
    }
  }
  mine.busy = false;
}

let lastFrame = performance.now();
function frame(now) {
  const passed = Math.max(0, (now - lastFrame) / 1000);
  lastFrame = now;
  if (run?.driving) {
    run.owed = Math.min(run.owed + passed, MAX_CATCH_UP);
    if (!run.busy) drive(run);
  }
  view.draw(game);
  showReadings();
  requestAnimationFrame(frame);
}

// ---- Messages ----

function showError(line, message) {
  const box = $("error");
  box.textContent = "";
  if (line) {
    const where = document.createElement("strong");
    where.textContent = `Line ${line}: `;
    box.append(where);
    errorLine = editor.addLineClass(line - 1, "background", "error-line");
    editor.scrollIntoView({ line: line - 1, ch: 0 }, 60);
  }
  box.append(message);
  box.hidden = false;
}

function clearErrorLine() {
  if (errorLine) editor.removeLineClass(errorLine, "background", "error-line");
  errorLine = null;
}

function clearMessages() {
  clearErrorLine();
  $("error").hidden = true;
  $("printed").hidden = true;
  $("printed").textContent = "";
}

function print(text) {
  const box = $("printed");
  box.textContent = (box.textContent + text).slice(-PRINT_KEEP);
  box.hidden = false;
  box.scrollTop = box.scrollHeight;
}

// ---- Readings ----

function gauge(label, kind) {
  const el = document.createElement("div");
  el.className = `gauge ${kind}`;
  el.innerHTML = `<span>${label}</span><output></output><div class="bar"><i></i></div>`;
  $("gauges").append(el);
  const number = el.querySelector("output");
  const fill = el.querySelector("i");
  return (value) => {
    number.textContent = value.toFixed(2);
    const from = kind === "motor" ? 50 : 0;
    const size = Math.abs(value) * (100 - from);
    fill.style.left = `${value < 0 ? from - size : from}%`;
    fill.style.width = `${size}%`;
  };
}

const gauges = {
  leftIr: gauge("Left sensor", "sensor"),
  rightIr: gauge("Right sensor", "sensor"),
  leftMotor: gauge("Left motor", "motor"),
  rightMotor: gauge("Right motor", "motor"),
};
const seconds = (t) => (t == null ? "–" : `${t.toFixed(2)} s`);

function showReadings() {
  gauges.leftIr(game.readings.left_ir);
  gauges.rightIr(game.readings.right_ir);
  gauges.leftMotor(game.robot.leftPower);
  gauges.rightMotor(game.robot.rightPower);
  $("lap").textContent = seconds(game.lapTime);
  $("last").textContent = seconds(game.laps.at(-1));
  $("best").textContent = seconds(game.best);
}

// ---- Saved code ----

const SAVED_CODE = "robox-garage-code";

// Storage can be full or switched off in the browser. The game still works without it.
function savedCode() {
  try {
    return localStorage.getItem(SAVED_CODE) ?? "";
  } catch {
    return "";
  }
}

function saveCode() {
  try {
    localStorage.setItem(SAVED_CODE, editor.getValue());
  } catch {}
}

// ---- Start up ----

$("run").onclick = start;
$("stop").onclick = stop;
$("restart").onclick = restart;
editor.on("change", clearErrorLine);
const saved = savedCode();
// An emptied editor brings the starter code back on the next load.
editor.setValue(saved.trim() ? saved : await (await fetch("starter.py")).text());
editor.clearHistory();
editor.on("change", saveCode); // after the first setValue, so untouched starter code is not saved
requestAnimationFrame(frame);
python.ready.then(
  () => run || setStatus("Ready at the start"),
  () => run || setStatus("Python did not load. Check your internet connection, then press Run")
);
