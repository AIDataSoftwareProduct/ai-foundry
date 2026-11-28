# librarian Decisions

## librarian-DEC-0001: Keep Public Repo Lean

Date: 2026-05-14
Status: accepted

Decision: The GitHub repo contains methodology, schemas, and reusable code. Real
data, generated databases, environment files, raw PDFs, and private corpus files
stay local.

Why: librarian will hold private research and operating knowledge. Public GitHub should
show the system design without leaking the corpus.

## librarian-DEC-0002: Markdown Is Source Of Truth, SQLite Is Rebuildable

Date: 2026-05-14
Status: accepted

Decision: Local markdown files under `data\` are the editable source of truth.
`data\knowledge.db` is generated and can be rebuilt.

Why: This keeps the system auditable and easy to repair while the schema is still
changing.

## librarian-DEC-0003: Metadata First, Promote Later

Date: 2026-05-14
Status: accepted

Decision: Unknown source columns are preserved as JSON metadata. They become
schema columns only after repeated evidence and real query need.

Why: Model catalogs vary widely. Premature columns would make librarian brittle.

## librarian-DEC-0004: librarian Uses Internal Sub-Agent Roles

Date: 2026-05-14
Status: accepted

Decision: librarian is operated through named internal roles: `librarian_orchestrator`,
`librarian_ingestor`, `librarian_schema_curator`, `librarian_stack_keeper`,
`librarian_board_librarian`, `librarian_quality_gate`, `librarian_eval_runner`, and
`librarian_chronicler`.

Why: The system needs separation of responsibility before it becomes a set of
separate processes or services.

## librarian-DEC-0005: Preserve Source-Specific Catalog Evidence Under Nested Metadata

Date: 2026-05-14
Status: accepted

Decision: Source-specific catalog evidence is stored under a nested metadata key,
such as `metadata.open_llms`, while common cross-source fields may also be copied
to top-level metadata keys for views.

Why: Different catalogs use different columns and meanings. Nesting keeps source
provenance clear while still letting librarian expose common fields such as year,
parameters, license, and context length.

## librarian-DEC-0006: Track Stack And Boards Outside The Chronicle

Date: 2026-05-14
Status: accepted

Decision: Stack state belongs in `docs\STACK.md`, and external whiteboard/canvas
URLs belong in `docs\BOARDS.md`. The chronicle records meaningful changes to
those registries, but it is not the registry itself.

Why: A changelog is append-only history. Stack and board references need to be
current, queryable, and easy to edit without searching through historical notes.

## librarian-DEC-0007: Role Names Should Express Distinct Jobs

Date: 2026-05-14
Status: accepted

Decision: Use distinct role names instead of repeating `steward`. Current names
are `librarian_schema_curator`, `librarian_stack_keeper`, `librarian_board_librarian`, and
`librarian_chronicler`.

Why: Reusing the same noun hides responsibility boundaries. librarian roles should make
the kind of work obvious from the name.

## librarian-DEC-0008: QA And Evaluation Are Separate Gates

Date: 2026-05-14
Status: accepted

Decision: librarian uses `librarian_quality_gate` for data-engineering validation and
`librarian_eval_runner` for retrieval/context/synthesis evaluation.

Why: A structurally valid database can still retrieve weak context or synthesize
bad answers. Data quality and answer quality need separate gates.

## librarian-DEC-0009: Role List Reconciled; librarian Owns Itself; Curator Scoped To Pipeline

Date: 2026-06-15
Status: accepted
Supersedes: parts of librarian-DEC-0004 (role enumeration)

Decision: Reconcile librarian's roles to the post-restructure reality and ratify the
system boundary rulings (SYS-DEC-0001..0005):

1. `librarian_orchestrator` is removed — request interpretation and routing are done by
   the parent librarian agent, not a separate role.
2. `librarian_ingestor` is a real role with an operating file (`agents/librarian_ingestor.md`),
   absorbing the former external "research" (librarian_ingest) capability.
3. The codename layer (librarian_ingest, librarian_chronicle, agent-builder) is killed across specs and contracts.
   librarian_ingest → `librarian_ingestor`; librarian_chronicle → `librarian_chronicler`; agent-builder → agent-builder.
4. librarian owns its own code, sub-roles, schema, evals, and self-maintenance with no
   agent-builder handoff (SYS-DEC-0001).
5. `librarian_schema_curator` is scoped to the librarian knowledge pipeline only; it is not a
   system-wide schema authority (SYS-DEC-0002).

Active roles (7): `librarian_ingestor`, `librarian_schema_curator`, `librarian_stack_keeper`,
`librarian_board_librarian`, `librarian_quality_gate`, `librarian_eval_runner`, `librarian_chronicler`.

Why: A flatten + rename (Agent_Core flattened, `librarian/project repo`→`librarian/repo`,
`agent-builder`→`agent-builder`, librarian_ingest/librarian_chronicle collapsed into librarian sub-roles) left four doc layers
inconsistent and naming librarian's boundary against agents that no longer exist
independently. This reconciles truth before agent-builder is specced.
