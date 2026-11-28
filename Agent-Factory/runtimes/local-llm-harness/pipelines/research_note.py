"""research_note pipeline — turn source text into a verified kb/ markdown note.

Chain (deterministic):
  1. extractor (json)  : pull structured facts from source
  2. reasoner (high)   : analyze practical implications
  3. synth (text)      : compose a draft markdown note
  4. critic (json)     : check draft against source facts
  5. refiner (text)    : fix issues  [ONLY runs if critic found issues]
  6. artifact          : write final markdown to kb/

Python decides whether step 5 runs (via the `needs_revision` flag computed in
a py step). The model never decides flow.
"""


def needs_revision(ctx: dict) -> bool:
    crit = ctx.get("critique", {})
    if not isinstance(crit, dict):
        return False
    return crit.get("verdict") == "needs_revision" or bool(crit.get("issues"))


def pick_final(ctx: dict) -> str:
    # if refiner ran, use it; else use the draft
    return ctx.get("refined") or ctx.get("draft", "")


PIPELINE = {
    "name": "research_note",
    "steps": [
        {"agent": "extractor", "in": "Source:\n{source}", "out": "facts"},
        {"agent": "reasoner",
         "in": "Facts:\n{facts}\n\nHardware context:\n{hardware}",
         "out": "analysis"},
        {"agent": "synth",
         "in": "Topic: {goal}\n\nFacts:\n{facts}\n\nAnalysis:\n{analysis}",
         "out": "draft"},
        {"agent": "critic",
         "in": "Source facts:\n{facts}\n\nDraft:\n{draft}",
         "out": "critique"},
        {"py": needs_revision, "out": "needs_revision"},
        {"agent": "refiner", "when": "needs_revision",
         "in": "Draft:\n{draft}\n\nIssues:\n{critique}",
         "out": "refined"},
        {"py": pick_final, "out": "final"},
    ],
    "artifact": {
        "path": "kb/{slug}.md",
        "content": "{final}\n",
    },
}
