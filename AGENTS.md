# hyperme-sh `.github` org profile

This repository holds the Hypermesh GitHub organization profile, shared reusable workflows, and composite actions. It is not a product service repo.

## Standing rules (single source of truth)

Engineering, deployment, tagging, release, TEST, vocabulary, and AI workflow rules live **once** in [FyberLabs/infra `AGENTS.md`](https://github.com/FyberLabs/infra/blob/main/AGENTS.md). Link there instead of copying or paraphrasing standing rules in this file or in PR text.

For how service repos tie issues to the public roadmap and durable feature docs, see **R56** in that file.

## Where design and research live

| Kind | Location |
| --- | --- |
| Public design docs and thin feature roadmap | [hyperme-sh/docs](https://github.com/hyperme-sh/docs) |
| Private competitive analysis and research | [hyperme-sh/research](https://github.com/hyperme-sh/research) |

## Repo-specific notes

- **`profile/README.md`** — Public org landing copy; keep product nouns aligned with [hyperme-sh/docs](https://github.com/hyperme-sh/docs), not a second rule source.
- **`.github/version-policy.json`** and **`scripts/check-version-policy.py`** — Offline guard for authorized pre-0.24.0 package version freezes in repos that opt in; enforcement runs in the `version-policy` workflow here. This does not restate infra release policy (auto `vX.Y.Z` / `latest` on merge lives under infra **R10–R12**).
- **`actions/publish-gateway-runtime`** and **`actions/publish-ci-receipt`** — Legacy composite actions retained for callers still pinned to this repo; do not add new channel-alias or bundle promotion actions here.
