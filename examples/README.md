# Inspect a single world

Run `python3.15 examples/trace.py primary` from the root. The default trace uses the stress setting and seed 60000. It shows the current weather and delivers a single reading for the selected source when a clear exposure reaches its release time.

In [the sequential implementation](../studies/primary/sequential.py), `observe(world, p)` constructs the initial public view. The evaluator calls `play(world, p, arm)` separately for each arm. Each invocation of `decide` receives an independent copy of the public history so far. Each frame records the weather at that clock, any readings due from earlier selections and the exposure chosen after those deliveries. The last frame only delivers results. A cloudy attempt uses capacity and returns no reading. Each classification uses the evidence available at its own deadline.

The `primary-trace/v2` output includes each arm's observation, decision, score and recovery. Each arm's `inputs` is the SHA-256 digest of its own canonical observation transcript. Its `action` digest uses the original decision encoding. Keep the simulator seed and evaluator outputs outside the policy interface.

## Replay the original ledgers

Use `python3.15 examples/trace.py primary --historical` or `python3.15 examples/trace.py second` to compare the original stress row with the corresponding ledger. The frozen primary observation includes potential readings of both sources at every clear eligible slot and the future weather. Its single shared input hash has a different meaning from the sequential hashes.

The sequential trace is a diagnostic on an existing synthetic world. Registered and native replays still use the frozen implementation. A new prospective result requires a separate dated protocol and draw.
