#!/usr/bin/env python3
import argparse, pathlib, re, subprocess, sys

ALLOW_IPS = {"127.0.0.1", "0.0.0.0", "255.255.255.255"}
# Patterns that indicate secrets/tokens/passwords/private keys.
SECRET_PATTERNS = [
    ("github_token", re.compile(r"\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|gho_[A-Za-z0-9]{20,}|ghu_[A-Za-z0-9]{20,}|ghs_[A-Za-z0-9]{20,}|ghr_[A-Za-z0-9]{20,})\b")),
    ("private_key", re.compile(r"-----BEGIN (?:RSA|OPENSSH|EC|DSA|PGP) PRIVATE KEY-----")),
    ("aws_key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z\-_]{20,}\b")),
    ("discord_token", re.compile(r"\b[MN][A-Za-z\d]{23,}\.[\w-]{6}\.[\w-]{27}\b")),
    ("password_assignment", re.compile(r"(?i)\b(pass(word)?|passwd|pwd|secret|api[_-]?key|auth[_-]?token|access[_-]?token|github[_-]?token)\b\s*[:=]\s*['\"](?!\s*$)(?!<[^>]+>)(?!YOUR_|CHANGEME|example|dummy|placeholder|null|none)[^'\"\s]{6,}")),
    ("url_with_credentials", re.compile(r"(?i)\bhttps?://[^/\s:@]+:[^/\s@]+@")),
]
IP_RE = re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")

# Files that should never be committed.
BLOCKED_NAMES = {
    ".env", ".env.local", ".env.production", ".env.development",
    "id_rsa", "id_ed25519", "id_dsa", "id_ecdsa",
    ".npmrc", ".pypirc", ".netrc",
}
BLOCKED_SUFFIXES = (
    ".pem", ".key", ".p12", ".pfx", ".jks", ".keystore", ".kdbx",
    ".ovpn", ".rdp",
)
# Allow known-safe vendor/binary strings.
ALLOW_LINE_SUBSTRINGS = [
    "publicKeyToken='6595b64144ccf1df'",  # Windows common controls manifest in winmm.dll
    "processorArchitecture='*' publicKeyToken='6595b64144ccf1df'",
]


def git(*args, cwd):
    r = subprocess.run(["git", *args], cwd=cwd, text=True, capture_output=True)
    if r.returncode != 0:
        return None
    return r.stdout


def list_files(repo, staged=False):
    if staged:
        out = git("diff", "--cached", "--name-only", "--diff-filter=ACMR", cwd=repo)
    else:
        out = git("ls-files", cwd=repo)
    if out is None:
        return []
    return [x for x in out.splitlines() if x.strip()]


def read_bytes(repo, rel, staged=False):
    p = pathlib.Path(repo) / rel
    if staged:
        # read staged blob
        r = subprocess.run(["git", "show", f":{rel}"], cwd=repo, capture_output=True)
        if r.returncode == 0:
            return r.stdout
    try:
        return p.read_bytes()
    except Exception:
        return b""


def is_probably_binary(data: bytes) -> bool:
    if not data:
        return False
    sample = data[:8192]
    if b"\x00" in sample:
        return True
    # high ratio of non-text bytes
    text = bytearray({7,8,9,10,12,13,27} | set(range(0x20, 0x100)))
    nontext = sum(b not in text for b in sample)
    return nontext / max(1, len(sample)) > 0.30


def scan_text(name, text, findings):
    for i, line in enumerate(text.splitlines(), 1):
        if any(s in line for s in ALLOW_LINE_SUBSTRINGS):
            continue
        for label, rx in SECRET_PATTERNS:
            if rx.search(line):
                # hide actual secret in output
                redacted = rx.sub("[REDACTED]", line)
                findings.append(f"{name}:{i}: blocked {label}: {redacted[:200]}")
        for ip in IP_RE.findall(line):
            if ip not in ALLOW_IPS:
                findings.append(f"{name}:{i}: blocked non-local IP address {ip}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--staged", action="store_true")
    args = ap.parse_args()
    repo = str(pathlib.Path(args.repo).resolve())
    findings = []
    for rel in list_files(repo, staged=args.staged):
        name = pathlib.Path(rel).name
        lower = rel.lower()
        if name in BLOCKED_NAMES or lower.endswith(BLOCKED_SUFFIXES) or "/.env" in f"/{lower}" or lower.startswith(".env"):
            findings.append(f"{rel}: blocked sensitive filename")
            continue
        data = read_bytes(repo, rel, staged=args.staged)
        if not data:
            continue
        if is_probably_binary(data):
            # scan extracted strings from binary-ish files too, but only for strong secrets
            try:
                text = data.decode("utf-8", errors="ignore")
            except Exception:
                continue
            for label, rx in SECRET_PATTERNS[:6]:  # strong secret patterns only
                m = rx.search(text)
                if m:
                    findings.append(f"{rel}: blocked {label} found in binary content")
            # do NOT flag IP-like version numbers in binaries; too many false positives
            continue
        else:
            text = data.decode("utf-8", errors="ignore")
            scan_text(rel, text, findings)

    if findings:
        print("SECRET/PRIVACY SCAN FAILED - push/commit blocked:")
        for f in findings[:80]:
            print(" -", f)
        if len(findings) > 80:
            print(f" - ... {len(findings)-80} more")
        return 1
    print("secret scan OK")
    return 0

if __name__ == "__main__":
    sys.exit(main())
