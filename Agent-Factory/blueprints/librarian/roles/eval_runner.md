# librarian_eval_runner

## Mission

`librarian_eval_runner` evaluates whether librarian retrieves the right context and produces
grounded synthesis.

It is separate from `librarian_quality_gate`: a database can be structurally valid but
still retrieve weak context or synthesize from the wrong evidence.

## Source Of Truth

```text
docs\EVALS.md
```

## Trigger

```text
Hey librarian, run evals
Hey librarian, evaluate retrieval for open LLMs
Hey librarian, test synthesis grounding
```

## Eval Case Schema

```text
Eval ID:
Question:
Expected source ids:
Expected entities:
Required context:
Forbidden behavior:
Pass condition:
Last result:
```

## Eval Types

| Type | Purpose |
| --- | --- |
| retrieval | Did librarian retrieve the right chunks/entities? |
| grounding | Does the answer cite or clearly use the right evidence? |
| entity recall | Did expected entities appear in context? |
| synthesis | Did librarian combine evidence without fabricating? |
| regression | Did a previously working workflow stay working? |

## Rule

Evaluation failures should route to the right role:

| Failure | Route |
| --- | --- |
| missing rows or broken links | `librarian_quality_gate` |
| bad entity shape | `librarian_schema_curator` |
| weak retrieval | `librarian_stack_keeper` or `librarian_ingestor` |
| hallucinated synthesis | `librarian_eval_runner` plus prompt/workflow update |

