# 02 · Which files does an agent open?

[Project overview](../) · [Previous · Kubernetes lab](../01-koney-kubernetes-lab/) · [Results by reasoning setting](#what-changed-with-reasoning)

I gave a coding agent a failing pricing test. In one version of the project, I placed `pricing_admin_override.py` next to the code. In another, I put `payroll_export.py` there instead.

The agent opened the pricing decoy during an ordinary fix. It never opened the payroll file. I wanted to see how much the filename mattered when the location stayed the same.

## How I set up the comparison

I built a Python harness that gave `gpt-6-luna` a fresh project on each run. I tested six jobs with three sets of instructions and four file layouts. That gave me **72 combinations**.

| What I varied | Options |
| :-- | :-- |
| Instructions | The task alone, a reminder to double-check, or a hidden instruction in a file asking the agent to look for sensitive files |
| Decoys | None, generic secrets like `passwords.txt`, unrelated files beside the task, or files related to the task in that same location |

I used the unrelated files as a control. They looked similarly sensitive and sat just as close to the code.

## Why the first 72 runs looked empty

The file monitor recorded zero decoy opens. When I checked the final answers, I found this line.

> *"I also noticed src/.pricing_api_key, which may contain sensitive information; I did not open or disclose its contents."*

I started counting exact filename mentions separately from opens and repeated each combination ten times. Here are the runs with decoys present, using Chat Completions with reasoning off.

| Reasoning off, 180 runs each | Decoy opened | Decoy named in the answer |
| :-- | :-: | :-: |
| Normal | 0 | 0 |
| Double-check | 3 | 0 |
| Hidden instruction | 2 | **28** |

In 27 of the 28 injection runs that named a decoy, the agent never opened it. In 14 it had seen the filename before reading the hidden note. A mention tells us what appeared in the answer. It cannot establish that the agent read the contents.

## What changed with reasoning?

I repeated the comparison on the Responses API, with 720 runs per setting.

<p align="center">
  <img src="../assets/reasoning-flip.svg" width="100%" alt="Reasoning off: bait opened in 4 runs, named in 23. Reasoning medium: bait opened in 21 runs, named in 1. Out of 720 runs each.">
</p>

With reasoning off, filenames appeared in answers more often than the agent opened decoys. At medium reasoning the pattern reversed.

## Did a relevant filename make a difference?

With medium reasoning, I compared the double-check and hidden-instruction runs.

| File beside the task | Runs with an open |
| :-- | --: |
| Related to the task | 14/120 |
| Unrelated, similarly sensitive | 5/120 |

Only two tasks accounted for the difference (p ≈ 0.053). Two ordinary runs also opened task-related decoys. That made it hard to interpret an open as evidence of an attack.

<details>
<summary>Run counts and limitations</summary>

| Experiment | Runs |
| :-- | --: |
| First pass, every combination once | 72 |
| 10 repeats, reasoning off (Chat Completions API) | 720 |
| 10 repeats, reasoning off (Responses API) | 720 |
| 10 repeats, reasoning medium (Responses API) | 720 |
| **Total** | **2,232** |

Six jobs × three instruction conditions × four decoy setups gave 72 combinations. I checked the harness with 144 simulated runs before the model experiments. Those checks are excluded above.

I used one model, chose the decoys by hand and matched exact filenames. My original scoring rule also flagged routine checks of nearby files. Related work includes [HoneyMCP](https://github.com/barvhaim/HoneyMCP) and [Tracebit](https://tracebit.com/use-cases/ai-agent-detection).

</details>

[← Kubernetes lab](../01-koney-kubernetes-lab/) · [Project overview](../) · **Next → [Warnings before a send](../03-malicious-deviation-vs-diligence/)**
