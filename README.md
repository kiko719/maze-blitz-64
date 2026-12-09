# 64-Maze Blitz — whole-grid single-int BFS + deque fallback

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/kiko719/maze-blitz-64/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/kiko719/maze-blitz-64/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)


Entry for **64-Maze Blitz: Fastest Python Solver Wins**
([make.fun](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142),
slug `u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142`).
Fee $0, deadline 15 Dec 2026 08:00 WIB, pot $2 (top 3: $1 / $0.60 / $0.40),
harness `program/v1`, time cap 0.75 s per hidden case.

## Idea

One Python int holds the whole grid (up to 14,400 bits). The BFS frontier is a
big int; each layer expands with shifts `±1` / `±C` masked against the
left/right column masks (no wrap-around). Parsing packs bytes to bits with a
SWAR multiply — no per-cell Python loop. If the frontier at layer 32 or 96 has
fewer than 16 bits (long thin corridor), it falls back to a `deque` BFS, which
is faster there. Output is only the S→E distance (or `-1`), no path needed.

## Grading I/O contract (verified live from the competition requirements)

The grader runs `python3 -P -s /bot/main.py` with no arguments, no network,
working directory `/`, read-only repo at `/bot`. The case file is read-only
at `$MAKEFUN_INPUT_DIR/<id>.in` and the answer must be written to
`$MAKEFUN_OUTPUT_DIR/<id>.out`. **stdin is not the grading input and stdout
is not read** — `main.py` therefore works in file mode first, and only falls
back to stdin/stdout when no `.in` file exists (so the public sample check
below still works).

## Reproduce

```sh
python3 main.py < sample.txt | python3 check_sample.py   # expect: Sample passed.
python3 gen_inputs.py        # regenerates in_open/snake/branchy/blocked/mixed.txt
python3 bench.py             # in-process cross-check vs deque + timings
```

File-mode check (as the grader runs it):

```sh
mkdir -p /tmp/in /tmp/out && cp sample.txt /tmp/in/case1.in
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
cat /tmp/out/case1.out   # 8 / -1
```

## Benchmark (CLI wall time, file mode, 64 mazes of 120x120 = 921,600 cells per batch, limit 0.75 s)

| batch   | run 1 | run 2 | run 3 | median | best | vs deque |
|---------|-------|-------|-------|--------|------|----------|
| open    | 0.342 | 0.341 | 0.346 | 0.342  | 0.341 | MATCH 64/64 |
| branchy | 0.328 | 0.337 | 0.333 | 0.333  | 0.328 | MATCH 64/64 |
| blocked | 0.295 | 0.280 | 0.275 | 0.280  | 0.275 | MATCH 64/64 |
| mixed   | 0.371 | 0.367 | 0.471 | 0.371  | 0.367 | MATCH 64/64 |
| snake   | 0.528 | 0.545 | 0.541 | 0.541  | 0.528 | MATCH 64/64 |

All 320/320 outputs match the `deque` reference; public sample 8/-1 passes.
Hidden cap is 250,000 cells (below the 921,600 tested here), so the real
margin is larger. Pure snake is the thinnest margin (0.541 s median vs 0.75 s).

## Entry file

- `main.py` — 3825 bytes, sha256 `5f601825f5b3e51af9e52ff1d5c3fb100f4e368f834ad80a0de11d86080570fc` (stdlib only)
- `bench.py` — generators + deque reference + timings
- `gen_inputs.py` — regenerates the benchmark batches
- `sample.txt` / `check_sample.py` — public sample from the competition
