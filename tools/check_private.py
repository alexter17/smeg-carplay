"""Stop private or risky data from reaching this public repository.
  python tools/check_private.py staged    files about to be committed (pre-commit hook)
  python tools/check_private.py history   every file, message and author in all commits (pre-push hook)
Extra private words, one per line, are read from .git/private-words.txt, which git never uploads."""
import re, subprocess, sys

OK_TYPES = (".md", ".py", ".c", ".h", ".sh", ".txt", ".json", ".gitignore", ".gitattributes", "LICENSE")
MAX_BYTES = 300_000
RULES = {
    "e-mail address": r"[\w.+-]+@(?!users\.noreply\.github\.com\b)[\w-]+\.[a-z]{2,}",
    "home folder path": r"(?i)\b[a-z]:[\\/]+users[\\/]+\w+|/(?:home|users)/\w+|/c/users/\w+",
    "vehicle number (VIN)": r"\bVF[0-9A-HJ-NPR-Z]{15}\b",
    "private key or certificate": r"-----BEGIN [A-Z0-9 ]+-----",
    "access token": r"\b(?:gh[opsru]_\w{20,}|github_pat_\w{20,}|sk-[\w-]{20,}|AKIA[0-9A-Z]{16})",
    "MAC address": r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b",
    "GPS position": r"(?<![\d.])-?\d{1,2}\.\d{4,}\s*[,;]\s*-?\d{1,3}\.\d{4,}",
}
ALLOWED = {"noreply@anthropic.com"}

def git(*a): return subprocess.run(["git", *a], capture_output=True, check=True).stdout
root = git("rev-parse", "--git-dir").decode().strip()
try: words = [w.strip() for w in open(f"{root}/private-words.txt", encoding="utf-8") if w.strip()]
except FileNotFoundError: sys.exit("BLOCKED: .git/private-words.txt is missing, so names cannot be checked.")
rules = {k: re.compile(v) for k, v in RULES.items()}
if words: rules["private word"] = re.compile("|".join(rf"(?<![a-z0-9]){re.escape(w)}(?![a-z0-9])" for w in words), re.I)
bad = []
def text(where, s):
    for n, line in enumerate(s.splitlines(), 1):
        for name, rx in rules.items():
            if any(m.group(0) not in ALLOWED for m in rx.finditer(line)): bad.append(f"{where}:{n}: {name}")
def blob(path, ref):
    data = git("cat-file", "blob", ref)
    text(f"file name {path}", path)
    if not path.endswith(OK_TYPES): bad.append(f"{path}: file type is not on the allowed list")
    elif len(data) > MAX_BYTES: bad.append(f"{path}: larger than {MAX_BYTES} bytes")
    elif b"\0" in data: bad.append(f"{path}: binary content")
    else: text(path, data.decode("utf-8", "replace"))
mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode == "staged":
    for p in git("diff", "--cached", "--name-only", "--diff-filter=ACMRT", "-z").decode().split("\0"):
        if p: blob(p, f":{p}")
elif mode == "history":
    seen = set()
    for c in git("rev-list", "--all").decode().split():
        text(f"commit {c[:7]} message/author", git("show", "-s", "--format=%an <%ae>%n%cn <%ce>%n%B", c).decode("utf-8", "replace"))
        for e in git("ls-tree", "-r", "-z", c).decode().split("\0"):
            if e:
                meta, p = e.split("\t", 1); ref = meta.split()[2]
                if (p, ref) not in seen: seen.add((p, ref)); blob(p, ref)
else: sys.exit(__doc__)
if bad: print("BLOCKED: private or risky data found:\n  " + "\n  ".join(sorted(set(bad)))); sys.exit(1)
print(f"check_private: {mode} is clean")
