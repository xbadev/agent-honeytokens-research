# Schema Check: What Koney v0.2.2 Actually Exposes

The paper describes many trap types. To see which ones the release actually lets you configure, I read the `DeceptionPolicy` schema straight out of the v0.2.2 install file, pinned to the release tag so the result can be reproduced.

**Source file:** [`dist/install.yaml` at tag v0.2.2](https://raw.githubusercontent.com/dynatrace-oss/koney/refs/tags/v0.2.2/dist/install.yaml)
**SHA-256:** `44dfa08536cd85ee1308225d4b64ac11ab975bef706066f4c5c271ae995d7933`

## Reproduce It

```bash
git clone --depth 1 --branch v0.2.2 https://github.com/dynatrace-oss/koney
cd koney/dist
sha256sum install.yaml
grep -ci istio install.yaml        # prints 0
```

```python
import yaml
docs = list(yaml.safe_load_all(open("install.yaml")))
crd = next(d for d in docs if d and d.get("kind") == "CustomResourceDefinition"
           and d["spec"]["names"]["kind"] == "DeceptionPolicy")
schema = crd["spec"]["versions"][0]["schema"]["openAPIV3Schema"]
trap = schema["properties"]["spec"]["properties"]["traps"]["items"]["properties"]
for name, field in trap.items():
    print(name, list(field.get("properties", {}).keys()) or "(no fields)")
```

## Output

```
captorDeployment      ['strategy']
decoyDeployment       ['strategy']
filesystemHoneytoken  ['fileContent', 'filePath', 'readOnly']
httpEndpoint          (no fields)
httpPayload           (no fields)
match                 ['any']
```

And the schema's own description of `containerSelector`:

```
Note: a bare "*" is NOT a wildcard — it is treated as a literal container name.
Use "glob:*" instead.
```

## What This Shows

- **One working trap type.** `filesystemHoneytoken` is the trap type with real fields.
- **HTTP traps are reserved, not built.** `httpEndpoint` and `httpPayload` exist as names with nothing inside them.
- **Istio is absent.** The word does not appear in the install file, though the paper spends two sections on it.
- **The selector rule changed.** The paper's sample policy uses `"*"` as a wildcard. The release reads it as a container literally named `*`.

A field appearing in the schema does not prove it works. That is what the [lab test](../README.md#what-happened-in-the-lab) was for.
