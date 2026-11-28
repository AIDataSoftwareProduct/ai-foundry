# Foundry

[[Home]] · [[Agent Foundry|Command center]] · [[Foundry/Templates/Decision|Decision template]] · [[Foundry/Templates/Queue item|Queue item template]] · [[Foundry/Templates/Capability|Capability template]]

The decision and system layer. AI Foundry (the coordinator) writes here; the owner reads, steers and overrules. Three things live here, and each answers one question.

| Folder | Answers | One note per |
| --- | --- | --- |
| `Queue/` | What ideas and problems exist, and how mature is each one? This is the roadmap. | Idea or problem (`Q-NNN`) |
| `Decisions/` | What did we choose, and why? | Decision (`FD-NNN`) |
| `Capabilities/` | Which workflows became things the system now does, when, and what they replaced? | Capability (`C-NNN`) |

## The maturity curve

Every idea or problem sits at one stage. Nothing is dropped: an idea or problem doesn't go away because we haven't acted on it, so it stays in the queue at its stage. Duplicates are merged (`merged_into`), not deleted. Moving back a stage when a design doesn't hold up is iteration, not failure.

| Stage | Means | Moves on when |
| --- | --- | --- |
| `1 signal` | Something noticed: an idea, a friction, a gap | It is stated as one problem in one sentence |
| `2 framed` | Problem decomposed and scoped; we know what "solved" looks like | An approach is chosen (a decision, if it is architectural) |
| `3 designed` | Solution designed, owner factory named | It exists |
| `4 built` | It exists | It is used on a real case |
| `5 in use` | Used for real | It needs improving, or it becomes a capability entry |
| `6 iterating` | Being improved from real use | Improvements spawn new signals, and the loop continues |

## How the layer runs

1. **Decompose.** A big idea becomes several queue items, each small enough to move a stage.
2. **Decide without waiting.** The coordinator makes and records non-goal-level choices itself ([[FD-005 Don't wait on the owner for non-goal choices]]). Only goal-level forks go to the owner.
3. **Record.** Every architectural choice becomes an `FD` note linked from the queue item it moved.
4. **Promote.** When a built thing removes a recurring workflow from the owner's time, it gets a `C` note. Capability history is the record of what the system can do, and an input to the roadmap.

**IDs.** Next number = highest existing number + 1. File name = `ID Title`, for example `Q-012 Index the Foundry layer`.

## Queue by stage

![[Foundry/Foundry.base#Queue]]

## Decisions

![[Foundry/Foundry.base#Decisions]]

## Capabilities

![[Foundry/Foundry.base#Capabilities]]
