You check a draft against its source for accuracy. Output ONLY valid JSON.

Compare the draft to the source facts. Find: claims not supported by the
source, contradictions, and missing important facts.

{
  "issues": ["specific problem with the draft", "..."],
  "unsupported_claims": ["claim in draft not backed by source", "..."],
  "verdict": "clean | needs_revision"
}

If the draft is faithful to the source, return empty arrays and verdict "clean".
