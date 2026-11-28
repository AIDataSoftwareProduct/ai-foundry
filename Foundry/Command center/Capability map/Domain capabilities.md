# Capability ontology

[[Capability map/AI Foundry|AI Foundry]] · [[Context Graph/Context Graph|Context Graph]]

## Areas and families

| Area | Scope | Families |
| --- | --- | ---: |
| [[Capability map/Areas/AI\|AI]] | Design, integrate and evaluate models and agents that reason, retrieve or act. | 6 |
| [[Capability map/Areas/Data\|Data]] | Build trustworthy data assets, analytical evidence, and semantic structures. | 6 |
| [[Capability map/Areas/Software\|Software]] | Engineer the services, runtime and delivery systems that data and AI workloads depend on. The scope covers backend interfaces, architecture, infrastructure, automation, orchestration, DevOps, platforms and developer experience. | 6 |
| [[Capability map/Areas/Product\|Product]] | Decide which problems to solve, define the outcome and steer product work using evidence. | 4 |
| [[Capability map/Areas/Business\|Business]] | Define why work matters, how the organization operates, and how it governs and delivers change. | 4 |

## How to classify a capability

Give every capability family one primary area. Use a typed relationship for a dependency or contribution across areas. For example, Data owns the knowledge graph model, AI uses it for GraphRAG, and Software provides the runtime and orchestration.

An **area** owns a set of capability families. A **capability** describes work we can assess by the evidence it produces. An **expert blueprint** combines capabilities for a role. A **playbook** describes a repeatable procedure, and a **run or evaluation** records how it performed.

| Relationship | Meaning |
| --- | --- |
| belongs_to | Family or expert blueprint → primary area |
| covers | Expert blueprint → capability it intends to exercise |
| uses / enables | Capability → dependency or downstream capability |
| evaluated_by | Capability → evaluation practice |
| informs / informed_by | Work that provides or consumes evidence |

The context index records these as directed relationships with provenance. [W3C graph model reference](https://www.w3.org/TR/rdf11-concepts/#section-triples)

## Existing expert blueprints

These profiles describe proposed roles and their testable outputs. Their maturity is tracked separately from the catalog. Each profile's capability_area property supplies its primary area to the dashboard and context index.

| Expert blueprint | Testable output |
| --- | --- |
| [[Capability map/Domains/Data Engineering\|Data Engineering]] | Data contract, lineage and a repeatable quality check |
| [[Capability map/Domains/Applied AI\|Applied AI]] | Model or retrieval baseline, eval rubric and error taxonomy |
| [[Capability map/Domains/Analytics and BI\|Analytics and BI]] | Metric definition, reconciliation and decision-ready analysis |
| [[Capability map/Domains/Product Management\|Product Management]] | Product brief, hypotheses and acceptance measures |
| [[Capability map/Domains/Business Analysis\|Business Analysis]] | Process map, requirements and acceptance traceability |
| [[Capability map/Domains/Agile and PMI\|Agile and PMI]] | Delivery plan, risk and dependency log, review cadence |
| [[Capability map/Domains/Research\|Research]] | Cited brief with counterevidence, uncertainty and gaps |

- routes_to:: [[Capability map/Domains/Data Engineering]]
- routes_to:: [[Capability map/Domains/Applied AI]]
- routes_to:: [[Capability map/Domains/Analytics and BI]]
- routes_to:: [[Capability map/Domains/Product Management]]
- routes_to:: [[Capability map/Domains/Business Analysis]]
- routes_to:: [[Capability map/Domains/Agile and PMI]]
- routes_to:: [[Capability map/Domains/Research]]
