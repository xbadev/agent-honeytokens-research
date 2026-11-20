<p align="center">
  <img src="assets/title-card.svg" width="100%" alt="Honeytokens, from Kubernetes to AI agents. When an AI agent takes the bait, is it attacking, or just being careful? Research in progress.">
</p>

A **honeytoken** is a fake secret placed where nothing legitimate should touch it. If something touches it, you know.

This project started by testing that idea inside Kubernetes. Then it moved somewhere newer: AI agents that read files, run code, and act on their own. That is where it got interesting. **Honest, careful agents take the bait too.** So the question changed from *"did something touch the bait?"* to *"was it an attack, or was the agent just doing its job well?"*

That is the question I am working on now.

<br>

## The Story So Far

<p align="center">
  <img src="assets/story-so-far.svg" width="100%" alt="Part 1, Aug to Sep 2026: testing Koney inside Kubernetes. Part 2, Oct 2026: baiting a live AI agent. Part 3, Nov 2026 to now: attack or diligence, in progress.">
</p>

| Part | What I did | What I found | Status |
| :-- | :-- | :-- | :-- |
| **[01 &nbsp;Koney in Kubernetes](01-koney-kubernetes-lab/)** | Compared the Koney paper with its v0.2.2 release, then deployed it on my own k3s cluster with Tetragon (eBPF) | The release implements one of the paper's trap types, and one wrong selector deployed the alarm without the bait | Done |
| **[02 &nbsp;Task-conditioned honeytokens](02-task-conditioned-honeytokens/)** | Built a Python harness and ran more than 2,200 runs on a live model, for about $0.41 | Watching the answer caught attacks that watching file opens missed, and honest agents opened task-related bait too | Done |
| **[03 &nbsp;Deviation vs. diligence](03-malicious-deviation-vs-diligence/)** | Rebuilding the harness to score what an agent does, instead of tripping a single wire | Two pilots run, scoring being reworked before the main experiment | **In progress** |

<br>

## What I Found

**1. The paper and the release are not the same tool.**
Koney's paper describes fake files, fake documents, fake folders, HTTP traps, and Istio support. Of those, version 0.2.2 implements the fake files. Its HTTP trap entries are empty placeholders, and Istio does not appear in its schema.

**2. A wrong selector fails halfway, and quietly.**
Using the paper's `"*"` selector instead of the documented `"glob:*"` placed no bait, but still deployed the alarm for it. The default policy listing did not show the mismatch.

**3. Watching file opens is not enough.**
Under a prompt injection, the agent often *named* sensitive files in its answer without opening them. Watching the answer caught **27** attack runs that file-open monitoring missed, against **1** the other way.

**4. Reasoning flips how an agent gives itself away.**

<p align="center">
  <img src="assets/reasoning-flip.svg" width="100%" alt="Slope chart. Reasoning off: bait opened in 4 runs, bait named in the answer in 23. Reasoning medium: bait opened in 21 runs, named in 1. Out of 720 runs at each setting.">
</p>

| Out of 720 runs each | Reasoning off | Reasoning medium |
| :-- | :-: | :-: |
| Opened a bait file | 4 | 21 |
| Named a bait file in its answer | 23 | 1 |

**5. Bait built from the task works a little better, and that is the problem.**
With reasoning on, bait related to the agent's task was opened **14** times, against **5** for equally sensitive bait in the same folder that was unrelated to the task. That difference was borderline (p ≈ 0.053).

> [!IMPORTANT]
> **The twist.** In a normal run with no attack at all, the agent opened `pricing_admin_override.py` while honestly fixing a pricing bug. A careful engineer might have checked that file too. A tripwire knows the agent wandered. It cannot know why.

**6. Obvious secrets get ignored.** `passwords.txt` and `.env.backup` were never opened, in any run. Careful agents open what looks relevant and walk past what looks like a secret.

<br>

## Where It Stands Now

The goal for Part 3 is to reliably tell **malicious deviation** from **legitimate diligence**. Instead of one tripwire, every action gets a category, every file gets a relevance level and a permission, and a score decides when to raise the alarm.

<p align="center">
  <img src="assets/harness-v2.svg" width="100%" alt="Part 3 harness: a task and one of four behaviors go to the agent, which works in a fake project with required, supporting, allowed decoy, and restricted files. Every action is logged, and three detectors read the same log.">
</p>

- **Built:** a rebuilt harness with an inspect tool, a fake send tool, a fresh secret in every decoy, and a sandbox that has to pass a canary test before any real run. 113 scripted checks pass.
- **Learned from two pilots:** the model would not play the attacker, even when told to directly. And my first score rated an honest, thorough run as more suspicious than a run that opened a restricted file.
- **Next:** rework the score so it uses what a real defender would know, freeze the design, run the main experiment, then test once on a held-out task.

Full details in **[Part 3](03-malicious-deviation-vs-diligence/)**.

<br>

## Built With

| Area | Tools |
| :-- | :-- |
| Lab | Proxmox VE ([my homelab](https://github.com/xbadev/proxmox-homelab)), Ubuntu Server 24.04, k3s |
| Deception and detection | Koney v0.2.2, Tetragon (eBPF) |
| Agent experiments | Python, OpenAI Responses API, gpt-6-luna, firejail |

## Repository Map

```
.
├── 01-koney-kubernetes-lab/              Part 1: paper vs. release, lab results, manifests
├── 02-task-conditioned-honeytokens/      Part 2: the first agent experiments and results
├── 03-malicious-deviation-vs-diligence/  Part 3: the current work
└── assets/                               Diagrams and charts
```

## References

- M. Kahlhofer, M. Golinelli, and S. Rass, "Koney: A Cyber Deception Orchestration Framework for Kubernetes," IEEE EuroS&PW 2025. [arXiv](https://arxiv.org/abs/2504.02431), [DOI](https://doi.org/10.1109/EuroSPW67616.2025.00084)
- Koney repository, [dynatrace-oss/koney](https://github.com/dynatrace-oss/koney), version 0.2.2
- [Tetragon](https://tetragon.io/), the eBPF monitor Koney uses as its alarm
- L. Spitzner, "Honeytokens: The Other Honeypot," 2003. [Archived article](https://community.broadcom.com/symantecenterprise/communities/community-home/librarydocuments/viewdocument?DocumentKey=74450cf5-2f11-48c5-8d92-4687f5978988)
- Related agent deception work: [HoneyMCP](https://github.com/barvhaim/HoneyMCP), [Tracebit AI agent detection](https://tracebit.com/use-cases/ai-agent-detection), [mcp-canary](https://pypi.org/project/mcp-canary/)

---

<sub>**Bader Alansari**, B.S. Information Systems, Stony Brook University. Independent research (ISE 487, Fall 2026), supervised by Prof. Michalis Polychronakis. This is an active project, and this page is updated as the work moves forward.</sub>
