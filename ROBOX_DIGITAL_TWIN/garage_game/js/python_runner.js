// The page's side of the Python worker. A call that takes too long gets its worker thrown
// away and replaced, so the page never waits on the player's code.

const LOAD_LIMIT = 5000; // ms for the code outside step()
const STEP_LIMIT = 2000; // ms for one step()
const STOP_GRACE = 250; // ms a call may still take after Stop

export class PythonRunner {
  constructor() {
    this.pending = null;
    this.loads = 0;
    this.#spawn();
  }

  /** Load the player's code. Gives { power, printed } or { error, printed },
   *  or null if it was abandoned before it began. */
  async load(code) {
    const mine = ++this.loads;
    await this.pending?.done; // a stopped call may still be finishing
    if (this.failed) this.#spawn();
    await this.ready;
    if (mine !== this.loads) return null;
    return this.#call("load", code, LOAD_LIMIT);
  }

  step(world) {
    return this.#call("step", JSON.stringify(world), STEP_LIMIT);
  }

  /** The answer to the current call is no longer wanted. */
  abandon() {
    this.loads++; // drops a load that is still waiting for Python to start
    const call = this.pending;
    if (call) setTimeout(() => call === this.pending && this.#replace({ printed: "" }), STOP_GRACE);
  }

  #spawn() {
    this.failed = false;
    this.worker = new Worker("js/python_worker.js");
    this.ready = new Promise((resolve, reject) => {
      const fail = (message) => {
        this.failed = true;
        reject(new Error(message));
      };
      this.worker.onerror = (e) => fail(e.message || "the Python worker did not start");
      this.worker.onmessage = ({ data }) => {
        if (data.type === "ready") resolve();
        else if (data.type === "failed") fail(data.message);
        else if (data.type === "reply") this.#finish(data.reply);
        else this.#replace({ error: { line: null, message: `Python crashed: ${data.message}` }, printed: "" });
      };
    });
    this.ready.catch(() => {}); // reported by load()
  }

  #call(call, argument, limit) {
    let finish;
    const done = new Promise((resolve) => (finish = resolve));
    const timer = setTimeout(() => {
      const where = call === "load" ? "Your code outside step()" : "step()";
      this.#replace({
        error: {
          line: null,
          message: `${where} ran for more than ${limit / 1000} seconds without finishing. Look for a loop that never ends.`,
        },
        printed: "",
      });
    }, limit);
    this.pending = { done, finish, timer };
    this.worker.postMessage({ call, argument });
    return done;
  }

  #finish(reply) {
    const call = this.pending;
    if (!call) return;
    clearTimeout(call.timer);
    this.pending = null;
    call.finish(reply);
  }

  #replace(reply) {
    this.worker.terminate();
    this.#spawn();
    this.#finish(reply);
  }
}
