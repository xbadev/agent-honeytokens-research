# Part 1: Koney in Kubernetes

**August to September 2026**

[Koney](https://github.com/dynatrace-oss/koney) is an open source Kubernetes operator from Dynatrace Research, the University of Trento, and Johannes Kepler University Linz. You write a `DeceptionPolicy`, and Koney plants fake files (honeytokens) inside your containers and watches them through [Tetragon](https://tetragon.io/), which uses eBPF to see file access at the kernel.

Each trap has two halves:

| | What it is |
| :-- | :-- |
| **Decoy** | The bait. The fake file an attacker finds. |
| **Captor** | The alarm. It watches the decoy and reports access. |

It was the starting point for the project. I wanted to answer two questions: **does the release match the paper, and does it work on a real cluster?**

<br>

## Paper vs. Release

I compared the [paper](https://arxiv.org/abs/2504.02431) (April 2025, published at IEEE EuroS&PW in July 2025) with the policy schema inside the v0.2.2 install file, pinned to the release tag.

| Capability | In the paper | In v0.2.2 |
| :-- | :-: | :-: |
| Fake files (honeytokens) | Yes | **Yes** |
| Fake documents | Yes | No |
| Fake folder structures | Yes | No |
| Fake HTTP endpoints | Yes | Name only, nothing behind it |
| HTTP header tampering | Yes | No |
| HTTP body tampering | Yes | No |
| Trap delivery through Istio | Yes | No |
| Trap monitoring through Istio | Yes | No |

**Three findings**

1. **The HTTP traps are placeholders.** Two HTTP entries exist in the schema, and both are empty. Space is reserved with nothing built into it yet.
2. **Istio is absent.** The paper spends two sections on placing traps in live web traffic through Istio. The word does not appear in the v0.2.2 install file.
3. **The paper and the release disagree on one field.** The paper uses `containerSelector: "*"` to mean every container. The release reads a bare `*` as a container literally named `*`.

The commands and output are in **[evidence/schema-check.md](evidence/schema-check.md)**, so anyone can rerun the check.

<br>

## The Lab

A single-node cluster built for this project on my [Proxmox homelab](https://github.com/xbadev/proxmox-homelab).

| Component | Detail |
| :-- | :-- |
| VM | `koney-lab`, Ubuntu Server 24.04, kernel 6.8, 4 GB RAM, 2 vCPU |
| Kubernetes | k3s v1.36.4 |
| Captor | Tetragon, installed with `dnsPolicy=ClusterFirstWithHostNet` as Koney requires |
| Koney | v0.2.2, the same release analyzed above |
| Workload | An nginx deployment labeled for the trap |

Before installing, I checked the three things eBPF monitoring depends on: the kernel version, whether the kernel exposes its own type information (BTF), and the control group version. All three were fine.

<br>

## What Happened in the Lab

**1. Installation worked on the first try.** That is worth saying, because the paper's authors report kernel trouble installing the monitoring piece in their own test clusters.

**2. The full trap chain works.** All four status conditions reported success. Reading the file from inside the container returned the fake token, and about **45 seconds** later the alert arrived. The alert named the file, the pod and container, the program that opened it, its process ID, the user it ran as, and the policy that created the trap.

**3. Alerts are delayed.** The paper explains that monitoring logs are processed every 30 seconds. Checking the logs right after opening the file shows nothing, which is easy to mistake for a failure.

**4. One wrong selector deployed an alarm with no bait.** I took the working policy and changed one meaningful line, from the documented form to the form in the paper's own example:

```diff
- containerSelector: "glob:*"   # current docs: every container
+ containerSelector: "*"        # the paper's example: matched no containers
```

The file path and policy name also changed, only so the two policies would not collide.

| Status | Result |
| :-- | :-- |
| Decoy | **Not deployed** (no objects matched) |
| Captor | **Deployed, reported as successful** |

Koney created an alarm for bait that was never placed. The detailed policy status did show the missing decoy, but the default policy listing only shows names and ages, so the mismatch was easy to miss. I tested one selector condition, so I am not generalizing this to other invalid policies.

**5. Cleanup worked.** Deleting the broken policy removed its captor and left the working policy alone.

<br>

## Run It Yourself

The exact manifests from the lab are in [manifests/](manifests/):

| File | What it does |
| :-- | :-- |
| [demo-app.yaml](manifests/demo-app.yaml) | The workload to protect, an nginx pod labeled for the trap |
| [policy-honeytoken.yaml](manifests/policy-honeytoken.yaml) | The working trap, using `glob:*` |
| [policy-paper-syntax.yaml](manifests/policy-paper-syntax.yaml) | The same trap with the paper's `*` selector |

With Tetragon and Koney v0.2.2 installed:

```bash
kubectl create namespace koney-demo
kubectl apply -f manifests/demo-app.yaml
kubectl apply -f manifests/policy-honeytoken.yaml
kubectl describe deceptionpolicy demo-servicetoken | tail -25

# trip the wire, then wait about 45 seconds for the alert
POD=$(kubectl get pod -n koney-demo -l app=demo-app -o jsonpath='{.items[0].metadata.name}')
kubectl exec -n koney-demo $POD -- cat /run/secrets/koney/service_token
kubectl logs -n koney-system -l control-plane=controller-manager -c alerts --since 5m

# the paper's selector
kubectl apply -f manifests/policy-paper-syntax.yaml
kubectl describe deceptionpolicy demo-paper-syntax | tail -25
```

<br>

## The Wider Landscape (Preliminary)

To see whether Koney is unusual, I needed to know what else exists. I used one rule to decide what counts: **a honeytoken is a fake thing placed where nothing legitimate should touch it, which reports when something does.** That split the tools into two groups, based on who does the watching.

| Tool | Group | How detection works |
| :-- | :-- | :-- |
| [Koney](https://github.com/dynatrace-oss/koney) | Local file access | Tetragon, watching at the kernel |
| [Kive](https://github.com/San7o/kivebpf) | Local file access | Its own eBPF program |
| [Beesting](https://github.com/patrickpichler/beesting) | Local file access | Its own eBPF program |
| [Canarytokens](https://github.com/thinkst/canarytokens) | Service and API | The opened file or used key calls home |
| [Tracebit](https://tracebit.com/platform/kubernetes) | Service and API | Cluster controller and cloud logs |
| [GitGuardian](https://docs.gitguardian.com/endpoint-protection/honeytoken-protection) | Service and API | Attempted use of the credential |
| [Acalvio](https://www.acalvio.com/products/shadowplex-cloud-security/) | Service and API | Native cloud APIs, no agents |

[SAP cloud-active-defense](https://github.com/SAP/cloud-active-defense) sits outside both groups. It injects decoys into live web responses through an Envoy proxy, close to the HTTP deception Koney's paper describes.

**Serverless.** In the open examples I found, serverless mostly shows up as a place to *run* a trap (for example [honeyLambda](https://github.com/0x4D31/honeyLambda)) rather than the thing being protected. Commercial vendors such as Acalvio state that they cover serverless functions. I did not find an openly inspectable tool that plants a decoy *inside* a serverless workload the way Koney does inside a container. That is an early observation from limited searching, not a conclusion.

<br>

## Where This Led

I sent this work to my advisor as a written report in September. The direction that came back was to map honeytoken ideas, look for gaps, and think beyond containers, including AI agents that misbehave. That became **[Part 2](../02-task-conditioned-honeytokens/)**.
