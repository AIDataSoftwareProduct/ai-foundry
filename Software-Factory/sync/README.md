# Sync to GitHub

AI Foundry is backed up to the public repo `AIDataSoftwareProduct/ai-foundry` once a week.

- `first-push.ps1`: one time. Moves the old history to `Knowledge-Factory/5-Archive/`, starts a fresh history, pushes.
- `register-weekly-task.ps1`: one time. Schedules `weekly-sync.ps1` for Sundays 20:00.
- `weekly-sync.ps1`: commits whatever git tracks with a dated message and pushes. Run it by hand any time.
- `pii_check.py`: runs before every commit and blocks it if a staged file contains an e-mail, phone, ID number or the owner's name.

What stays out of the public repo is set in the root `.gitignore`: personal files (`_to-Gen-Docs/`, Gen Docs), the vision, decision and queue notes, the owner's own knowledge notes, office files, PDFs and media.
