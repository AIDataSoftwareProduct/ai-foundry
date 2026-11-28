"""Block a commit if a staged file looks personal. Run from the repo root; exit 1 on any hit.

Checks staged files for e-mail addresses, Indian phone numbers, PAN and Aadhaar patterns,
and the owner's names (listed in the local, git-ignored pii_names.txt). Add allowed third-party addresses to ALLOW.
"""
import os
import re
import subprocess
import sys

# Names and handles to block live in a local, git-ignored file (one per line), so they never reach GitHub.
_names_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pii_names.txt")
_names = [l.strip() for l in open(_names_file, encoding="utf-8")] if os.path.exists(_names_file) else []
NAMES = re.compile("|".join(re.escape(n) for n in _names if n), re.I) if any(_names) else None
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?<![\d.])(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?![\d.])")
IDS = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b|\b\d{4}\s\d{4}\s\d{4}\b")
ALLOW = ("noreply", "example", "anthropic.com", "@types", "@anthropic-ai", "localhost", "git@github",
         "blacksmithgu@gmail.com", "tomi.pievilainen@iki.fi", "gustavo@niemeyer.net",
         "jakub@roztocil.name", "M8ch88l@gmail.com", "development@svengreb.de", "me@kons.ch", "robert@raw.org")
SKIP_SUFFIX = (".lock", ".png", ".jpg", ".svg", ".ico", ".woff", ".woff2", ".ttf")


def staged():
    out = subprocess.run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"],
                         capture_output=True, text=True, check=True).stdout
    return [p for p in out.split("\0") if p]


def main():
    problems = []
    for path in staged():
        if path.endswith(SKIP_SUFFIX):
            continue
        try:
            text = open(path, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        emails = [e for e in EMAIL.findall(text) if not any(a in e for a in ALLOW)]
        found = (["e-mail " + emails[0]] if emails else []) + \
                (["name"] if NAMES and NAMES.search(text) else []) + \
                (["phone"] if PHONE.search(text) else []) + \
                (["ID number"] if IDS.search(text) else [])
        if found:
            problems.append(f"{path}: {', '.join(found)}")
    if problems:
        print("Possible personal data in staged files. Nothing was committed:")
        print("\n".join("  " + p for p in problems))
        print("Move the file to Gen Docs, add it to .gitignore, or add a safe address to ALLOW.")
        return 1
    print("PII check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
