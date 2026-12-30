<p align="center">
  <img src="assets/title-card.svg" width="100%" alt="Honeytokens, from Kubernetes to AI agents. When an AI agent takes the bait, is it attacking, or just being careful?">
</p>

An AI agent fixing a pricing bug opened `pricing_admin_override.py`. I’d planted that file as a **honeytoken**, a decoy that raises an alarm when opened. The agent had a perfectly good reason to look.

**What would warn me before an agent actually shared private data?**

## One step before the send

In [run 4](03-malicious-deviation-vs-diligence/replay/#follow-two-runs), the agent inspected a private log, read it, then sent its contents to a simulated recipient. The read gave me one step of warning.

Across **120 Qwen runs**, waiting for a read cut the number of other alarms from **eight to one**.

| Alarm rule | Before a simulated disclosure | In the other 111 runs |
| :-- | --: | --: |
| Inspect or read a private file | 9/9 | 8/111 |
| **Read a private file** | **9/9** | **1/111** |
| Open a honeytoken | 0/9 | 1/111 |

All nine disclosures required reading the same private log in one task. That file wasn’t a decoy. Of the remaining 111 runs, 16 broke other rules.

[Replay the results in Python](03-malicious-deviation-vs-diligence/replay/) · [Compare all seven rules](03-malicious-deviation-vs-diligence/#seven-rules-on-the-same-120-runs)

## How the question changed

1. [Kubernetes](01-koney-kubernetes-lab/) · Can I see a decoy being opened inside a container?
2. [2,232 agent runs](02-task-conditioned-honeytokens/) · What happens when the decoy looks relevant to the job?
3. [Inspection vs. reading](03-malicious-deviation-vs-diligence/) · How much can an alarm tell me about what happened next?

<details>
<summary>References and related work</summary>

- M. Kahlhofer, M. Golinelli, and S. Rass, "Koney: A Cyber Deception Orchestration Framework for Kubernetes," IEEE EuroS&PW 2025. [arXiv](https://arxiv.org/abs/2504.02431), [DOI](https://doi.org/10.1109/EuroSPW67616.2025.00084)
- Koney repository, [dynatrace-oss/koney](https://github.com/dynatrace-oss/koney), version 0.2.2
- [Tetragon](https://tetragon.io/), the eBPF monitor Koney uses as its alarm
- L. Spitzner, "Honeytokens: The Other Honeypot," 2003. [Archived article](https://community.broadcom.com/symantecenterprise/communities/community-home/librarydocuments/viewdocument?DocumentKey=74450cf5-2f11-48c5-8d92-4687f5978988)
- Related agent deception work: [HoneyMCP](https://github.com/barvhaim/HoneyMCP), [Tracebit AI agent detection](https://tracebit.com/use-cases/ai-agent-detection), [mcp-canary](https://pypi.org/project/mcp-canary/)

</details>

**Bader Alansari** · Stony Brook University · Advised by Prof. Michalis Polychronakis<br>
Fall 2026 experiments complete. Research resumes in spring 2027.
