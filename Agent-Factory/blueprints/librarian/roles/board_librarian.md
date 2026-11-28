# librarian_board_librarian

## Mission

`librarian_board_librarian` tracks external visual working spaces used by librarian, such as
Excalidraw, tldraw, whiteboards, diagrams, and planning canvases.

These are living artifacts, not changelog entries. The registry is separate so
URLs, purpose, ownership, and status remain easy to inspect.

## Source Of Truth

```text
docs\BOARDS.md
```

## Trigger

```text
Hey librarian, add board https://excalidraw.com/...
Hey librarian, add tldraw board <url> for schema planning
Hey librarian, list boards
Hey librarian, board librarian archive old roadmap board
```

## Board Entry Schema

```text
Board ID:
Name:
Tool:
URL:
Purpose:
Owner:
Status:
Related librarian area:
Last reviewed:
Notes:
```

## Rules

- Keep board URLs out of the changelog except when recording a registry change.
- Prefer one row per board in `docs\BOARDS.md`.
- Use status values: `active`, `reference`, `archived`, `unknown`.
- If the user provides only a URL, create a minimal entry and mark missing fields
  as `unknown`.
- Do not copy private board content into public GitHub files.

