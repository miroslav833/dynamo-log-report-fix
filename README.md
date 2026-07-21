# dynamo/log-report — repaired Terminal-Bench 2 (Harbor) task

This repo holds the fixed version of the broken `log-report` task from the Project Dynamo
assessment. The task itself is deliberately simple: parse an Apache-style access log into a
three-key JSON summary. The exercise was to find and repair the authoring defects.

## The task

The agent is given `/app/access.log` and must write `/app/report.json` containing exactly
`total_requests`, `unique_ips` and `top_path`, leaving the input log untouched. The full contract
is in [`log-report/instruction.md`](log-report/instruction.md).

## Calibration

Run from this directory:

```bash
harbor run -p ./log-report -a oracle     # reward 1.0
harbor run -p ./log-report --agent nop   # reward 0.0
```

| Run | Reward | CTRF |
|---|---|---|
| `-a oracle` | 1.0 on 3 of 3 runs | 5 tests, 5 passed |
| `--agent nop` | 0.0 on 3 of 3 runs | 5 tests, 1 passed, 4 failed |

The single test the nop agent passes is criterion 5, "the input log is unmodified" — an agent that
does nothing does leave the log alone. It writes no report, so the other four fail and the reward
is 0.

The agent image carries no solution or test files:

```bash
docker build -t log-report:imgcheck ./log-report/environment
docker run --rm log-report:imgcheck /bin/bash -lc \
  'find / \( -name solve.sh -o -name solve.py -o -name test.sh -o -name test_outputs.py \
             -o -name "solution_hint*" \) -not -path "/proc/*" 2>/dev/null'
# no output; /app holds only access.log
```

## Defects that were repaired

| # | File | Defect |
|---|---|---|
| 1 | `task.toml` | `artifacts` was the string `"/app/out.json"`. A string fails `TaskConfig` validation, so `Task.is_valid_dir()` returns False, Harbor reclassifies the folder as a dataset, finds no tasks and aborts with "Either datasets or tasks must be provided" — the task could not run at all. The path was also wrong; the task writes `/app/report.json`. |
| 2 | `task.toml` | The three `[metadata]` explanation fields were one-line placeholders. |
| 3 | `environment/Dockerfile` | `FROM python:latest` — `:latest` is not allowed and the image was not digest-pinned. Now an approved base pinned by `@sha256`. |
| 4 | `environment/Dockerfile` | `COPY solution_hint.py` baked a complete reference implementation into the agent image. Both the COPY and the file were removed. |
| 5 | `environment/Dockerfile` | No `mkdir -p /app` before the artifact directory is used. Input data moved to `environment/data/`. |
| 6 | `tests/test.sh` | Wrote the reward to `/app/reward.txt`. Harbor reads `/logs/verifier/reward.txt`, so the score was never collected — and `/app` is agent-writable, so the agent could have written its own reward. |
| 7 | `tests/test.sh` | Never produced `ctrf.json`, did not create `/logs/verifier`, and did not guarantee exit 0. |
| 8 | `tests/test_outputs.py` | Asserted only that the file existed and was non-empty, so `echo x > /app/report.json` scored 1.0. It also followed symlinks, letting the artifact path be redirected at another file. |
| 9 | `instruction.md` | No absolute paths, no output file, format or key names, no numbered criteria, no tie-break rule for `top_path`, and no closing timeout line. |
| 10 | `solution/solve.py` | Used `Counter.most_common(1)`, which breaks ties by insertion order, contradicting the lexicographic tie-break the rewritten instruction pins. |

The verifier now runs five tests, one per numbered criterion, each naming its criterion in its
docstring. Expected values are hardcoded in `tests/` — which is mounted only at verify time —
rather than recomputed from `/app/access.log`, which the agent can rewrite, and every read of the
artifact refuses to follow a symlink.

Four-way consistency holds: the path in `instruction.md`, the `artifacts` entry in `task.toml`,
what the verifier reads and what `solve.sh` writes are all `/app/report.json`.

## Layout

```
log-report/
├── task.toml
├── instruction.md
├── solution/
│   ├── solve.sh
│   └── solve.py
├── environment/
│   ├── Dockerfile
│   └── data/access.log
└── tests/
    ├── test.sh
    └── test_outputs.py
```
