---
id: C-004
owner: Software Factory
since: 2026-11-26
replaced: "Re-explaining background to each new agent or session"
queue: ""
decisions: ["[[KF-DEC-20261126-001]]"]
---

## What it does
Indexes vault notes, decisions and evidence into a local graph, and hands an agent a bounded context packet for a question.

## What it replaced
Pasting background into each new session by hand, the "holding large context" workflow.

## How to use it
`python Software-Factory/vault-tools/context_index.py refresh`, then request a packet (workflow note: [[Capability map/Workflows/Context packet]]).

## History
- 2026-11-26 · ranking fix recorded in [[KF-DEC-20261126-001]] (16 of 19 checks to 19 of 19). Back-filled on 2026-11-28.
- Gap: the new `Foundry/` layer is not indexed yet, see [[Q-009 Index the Foundry layer]].
