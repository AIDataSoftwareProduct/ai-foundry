# Factory audit loop

[[Capability map/Latest factory audit|Current findings]] · [[Capability map/Factory self-assessment|Maturity and backlog]]

1. **Frame.** Write the observed problem, affected record or run, and the outcome that would change your decision. Add a failing case before changing the behavior when possible.
2. **Run the baseline.** Use the committed or workspace suite and a fixed corpus. The checker records the corpus, case-file digest, search engine and grader hashes, model identity, observed ranks, and graph provenance.
3. **Change one thing.** Use a scoped fix and keep the prior evidence. Make approval explicit where the OS lifecycle requires it.
4. **Rerun.** Compare on the same corpus, suite, and model. A failed case becomes an open gap. A pass that becomes a failure becomes a regression. Model or harness errors are recorded separately.
5. **Learn.** Put the finding in review, record the chosen action in a decision note, and retain a regression case. Use the next run to verify the outcome.

From the workspace root, run:

    python "Software-Factory/vault-tools/factory_audit.py" --model nomic-embed-text --label review

Use the same command without the model flag for a fast keyword and graph check. If the notes or decision logs changed, first run the context refresh with the same model. The audit returns exit code 2 when a case fails or errors. The generated audit view is excluded from the retrieval corpus to keep audit output from contaminating the next run.

The checker publishes proposals and keeps immutable JSON run records under the vault's tools directory. Approval, implementation, and release decisions are recorded by the responsible person or harness under the existing lifecycle.

- evaluates:: [[Context Graph/Context Graph]]
- supports:: [[Capability map/Factory self-assessment]]
