# The base spec — every build inherits these

- Checks and tests are written and registered by terminal Claude, never by the build. A step that needs a new one asks for it.
- One job per step — "write, register, and run" is three steps.
- A finished step ticks with the check's output as its evidence.
- A question is a spec gap — the answer goes into this spec, and the build parks until it does.
- A step's check is registered under the step's `check_id` and prints its proof on success. A silent check cannot tick.
