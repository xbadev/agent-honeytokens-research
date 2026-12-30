# Test the two container selectors

[Back to the Kubernetes lab](../) · [Policy schema](../evidence/schema-check.md)

I used a test cluster with Tetragon and Koney v0.2.2 installed. Run these commands from this directory with a fresh `koney-demo` namespace.

## 1. Deploy nginx and the working policy

The [deployment](demo-app.yaml) has the label that the [working policy](policy-honeytoken.yaml) selects. The policy uses `glob:*` to match every container.

```bash
kubectl create namespace koney-demo
kubectl apply -f demo-app.yaml
kubectl rollout status -n koney-demo deployment/demo-app
kubectl apply -f policy-honeytoken.yaml
kubectl describe deceptionpolicy demo-servicetoken
```

Check that both decoy and captor deployment succeeded before reading the file. If the operator is still applying the policy, repeat the describe command.

## 2. Read the token and check the alert

```bash
kubectl exec -n koney-demo deployment/demo-app -- cat /run/secrets/koney/service_token
```

I got the fake token back immediately. The alert appeared about 45 seconds later. Look for the file path and the process that opened it.

```bash
kubectl logs -n koney-system -l control-plane=controller-manager -c alerts --since=5m
```

## 3. Compare the second policy

The [second policy](policy-paper-syntax.yaml) uses the bare asterisk from the paper.

```bash
kubectl apply -f policy-paper-syntax.yaml
kubectl describe deceptionpolicy demo-paper-syntax
```

In my lab, the captor deployed but the decoy had no matching containers. Compare the two conditions in the detailed status. The default list hides that distinction.

[Return to the findings](../#what-happened-in-the-lab)
