# 01 · Honeytokens in Kubernetes

[Project overview](../) · [Lab commands](manifests/) · [Schema check](evidence/schema-check.md)

I used [Koney](https://github.com/dynatrace-oss/koney) to put a fake service token inside an nginx container. [Tetragon](https://tetragon.io/) monitored file access through eBPF. I wanted to check both halves of the setup. Did the file reach the container, and could I see which process opened it?

## Lab setup

A single-node cluster built for this project on my [Proxmox homelab](https://github.com/xbadev/proxmox-homelab).

| Component | Detail |
| :-- | :-- |
| VM | `koney-lab`, Ubuntu Server 24.04, kernel 6.8, 4 GB RAM, 2 vCPU |
| Kubernetes | k3s v1.36.4 |
| Captor | Tetragon, installed with `dnsPolicy=ClusterFirstWithHostNet` as Koney requires |
| Koney | v0.2.2, Kubernetes operator |
| Workload | An nginx deployment labeled for the trap |

Before installing, I checked the three things eBPF monitoring depends on: the kernel version, whether the kernel exposes its own type information (BTF), and the control group version. The VM passed all three checks.

## What happened in the lab

I applied the [working policy](manifests/policy-honeytoken.yaml) and read `/run/secrets/koney/service_token` with `cat` inside the pod. The command returned the fake token immediately. The alert took **about 45 seconds** to appear.

The alert identified the file, pod, container, process, PID, user and policy. The [paper](https://arxiv.org/abs/2504.02431) describes a 30-second log processing interval, so I allowed time for processing before checking for a missing alert.

### A monitor with no file to watch

I tested the [selector from the paper](manifests/policy-paper-syntax.yaml) alongside the working policy. I used a separate policy name and file path so the two tests could coexist.

| Container selector | Decoy file | Monitor (captor) |
| :-- | :-- | :-- |
| `"glob:*"` | Present | Deployed |
| `"*"` | Missing | Deployed |

In v0.2.2, the bare asterisk matched no containers. The default policy listing showed only names and ages. **Checking the detailed policy status** was how I found the mismatch. The decoy reported no matching objects while the captor reported success.

Deleting the second policy removed its monitor and left the working setup intact. [Run both checks with the lab manifests](manifests/).

## What the release supports

The paper describes several ways to deploy traps. I checked which ones I could configure in the [v0.2.2 policy schema](evidence/schema-check.md).

| Feature | What I found in v0.2.2 |
| :-- | :-- |
| Fake files | Configurable and tested on the cluster |
| Fake documents and folder structures | No corresponding trap types |
| HTTP traps | Empty schema entries for endpoint and payload |
| Istio integration | No mention in the install manifest |

<details>
<summary>Related tools and serverless deployments</summary>

I also compared where other tools observe access. These are examples of monitoring approaches, and some tools support more than one.

| Tool | Group | How detection works |
| :-- | :-- | :-- |
| [Koney](https://github.com/dynatrace-oss/koney) | Local file access | Tetragon, watching at the kernel |
| [Kive](https://github.com/San7o/kivebpf) | Local file access | Its own eBPF program |
| [Beesting](https://github.com/patrickpichler/beesting) | Local file access | Its own eBPF program |
| [Canarytokens](https://github.com/thinkst/canarytokens) | Service and API | The opened file or used key calls home |
| [Tracebit](https://tracebit.com/platform/kubernetes) | Service and API | Cluster controller and cloud logs |
| [GitGuardian](https://docs.gitguardian.com/endpoint-protection/honeytoken-protection) | Service and API | Attempted use of the credential |
| [Acalvio](https://www.acalvio.com/products/shadowplex-cloud-security/) | Service and API | Native cloud APIs, no agents |

[SAP cloud-active-defense](https://github.com/SAP/cloud-active-defense) injects decoys into live web responses through an Envoy proxy, close to the HTTP deception Koney's paper describes.

**Serverless.** In the open examples I found, serverless mostly shows up as a place to *run* a trap (for example [honeyLambda](https://github.com/0x4D31/honeyLambda)) rather than the thing being protected. Commercial vendors such as Acalvio state that they cover serverless functions. I did not find an openly inspectable tool that plants a decoy *inside* a serverless workload the way Koney does inside a container. That is an early observation from limited searching, not a conclusion.

</details>

The Kubernetes alert told me which process opened a file. For a coding agent, I also wanted to know whether the file looked useful for the job.

[Project overview](../) · **Next → [Testing which files an agent opens](../02-task-conditioned-honeytokens/)**
