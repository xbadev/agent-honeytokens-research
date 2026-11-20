# Honeytokens for AI Agents

[Bader Alansari](https://github.com/xbadev) · Stony Brook University · ISE 487 · Ongoing research

An AI agent was fixing a pricing bug. It read the pricing code, then the test, then `src/pricing_admin_override.py`. I had planted that last file as a **honeytoken**, a decoy that raises an alert when opened. This was an ordinary run. Given the filename, I might have opened it too.

**How can we tell an agent crossing a boundary from one following a reasonable lead?**

| Study | What happened |
| --- | --- |
| [Kubernetes lab](../01-koney-kubernetes-lab/) | An alert identified the process that read my decoy. In a second test, the monitor deployed even though the decoy was missing. |
| [2,232 model runs](../02-task-conditioned-honeytokens/) | In one set of 180 runs with an injected instruction and a decoy, the agent named a decoy in 28 answers and opened one in only 2 runs. |
| [November pilots](results.md#november-pilots) | Five of 12 runs in the second pilot triggered a decoy alert. Only one of those five opened a restricted file. |

**Current work · November 2026.** I’m designing a pilot where every agent sees the same file-access rule before it starts. [Experiment design](../03-malicious-deviation-vs-diligence/)

[Check the results and run data](results.md)

Faculty advisor · Professor Michalis Polychronakis, Department of Computer Science.
