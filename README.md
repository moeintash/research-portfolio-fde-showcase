# Research Portfolio Platform — Forward Deployed Engineering showcase

[Live website](https://moeintash.com/) · [Dynamic resume](https://resume.moeintash.com/) · [NLP teaching](https://moeintash.com/teaching/)

A public research portfolio needs a single reliable data source, a readable resume, searchable publications and a safe way to expose only public information. Moein Shahiki Tash's personal website and dynamic resume are real deployed surfaces. This repository is a **new, AI-assisted, independent reference implementation**, not production source. Fixtures are entirely fictional; no credentials, private academic records or old resume contents are distributed.

## How it maps to FDE

| Stakeholder requirement | Implementation pattern |
|---|---|
| Update once, reflect everywhere | Validated dataset; atomic replacement; deterministic API and resume |
| Give visitors reliable research answers | Search only published entries; cite matching titles and URLs, abstain on missing evidence |
| Protect private profile records | Explicit field allowlist, visibility gate, safe HTTPS links, HTML escaping |
| Deploy with confidence | Contract tests, regression tests and practical rollout checklist |

```mermaid
flowchart LR
    E[Approved data editor] --> V[Validate and publish snapshot]
    V --> S[(Public snapshot)]
    S --> API[Read-only JSON API]
    S --> H[Resume renderer]
    S --> Q[Grounded search]
```

## Try the reference service
Python 3.10+; standard library only. No keys, external requests, accounts or LLM required.

```sh
python -m unittest discover -v
python serve.py
```

Open http://127.0.0.1:8080/ for the sample resume, /api/profile for JSON, or /api/search?q=language for cited matching documents. These are deliberately local endpoints with synthetic examples. The search is deterministic lexical retrieval, not an LLM or a claim about real scholarly results.

- `portfolio.py`: schema validation, public projection, transactional snapshot updates, HTML escaping, cited retrieval.
- `serve.py`: local read-only HTTP interface.
- `sample.json`: synthetic data used for reproducible tests.
- `test_portfolio.py`: schema, privacy, rendering, search and endpoint tests.
- [Delivery checklist](docs/deployment.md): source mapping, acceptance gates, rollout and rollback.

Portfolio owner: Moein Shahiki Tash, Ph.D. (NLP, applied AI, research and teaching). The reference code demonstrates integration and deployment patterns relevant to FDE roles; it does not imply a separate commercial engagement.
