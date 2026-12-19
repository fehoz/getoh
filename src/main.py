"""getoh: indent guard.

Each non-blank line is one string. Its leading whitespace is checked against
a four-space indent: ``ok`` if already clean, ``fix`` if it can be normalised
(tabs or Unicode spaces), ``warn`` if the depth is not a multiple of four.

>>> classify("    x")
('ok', '    x')
>>> classify("\\tx")
('fix', '    x')
>>> classify("  x")
('warn', '  x')
>>> classify("\\u00a0\\u00a0\\u00a0\\u00a0x")
('fix', '    x')
>>> import tempfile, os
>>> p = os.path.join(tempfile.mkdtemp(), "t.txt")
>>> _ = open(p, "w").write("a\\n\\tb\\n   c\\n")
>>> run([p])  # doctest: +ELLIPSIS
getoh: string 1: ok - a
getoh: string 2: fix - ...b
getoh: string 3: warn -    c
1
>>> run(["--strict", p])  # doctest: +ELLIPSIS
getoh: string 2: fix - ...b
1
>>> run(["--report", "json", "--fix", p])
{"string": 1, "status": "ok", "text": "a"}
{"string": 2, "status": "fix", "text": "\\tb"}
{"string": 3, "status": "warn", "text": "   c"}
1
>>> open(p + ".fixed").read()
'a\\n    b\\n   c\\n'
>>> run(["--quiet", p])
1
>>> run([])
2
"""
import json
import sys

VERSION = "0.3.7"
USAGE = "usage: getoh [--fix] [--quiet] [--strict] [--stdin] [--report json] FILE"


def classify(line):
    """Return (status, normalised_line) for one string."""
    body = line.lstrip()
    lead = line[: len(line) - len(body)]
    norm = "".join("    " if c == "\t" else " " for c in lead)
    if len(norm) % 4:
        return "warn", line
    return ("ok" if norm == lead else "fix"), norm + body


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    opts = {"--fix": False, "--quiet": False, "--strict": False, "--stdin": False}
    as_json = False
    paths = []
    args = list(argv)
    while args:
        a = args.pop(0)
        if a in opts:
            opts[a] = True
        elif a == "--report":
            if not args or args.pop(0) != "json":
                print("getoh: --report only supports json", file=sys.stderr)
                return 2
            as_json = True
        elif a == "-":
            opts["--stdin"] = True
        elif a.startswith("-"):
            print("getoh: unknown flag " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if not opts["--stdin"] and len(paths) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if opts["--stdin"] else open(paths[0], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as exc:
        print("getoh: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    found = []
    fixed = []
    n = 0
    for line in text.splitlines():
        if not line.strip():
            fixed.append("")
            continue
        n += 1
        status, norm = classify(line)
        fixed.append(norm)
        if opts["--strict"] and status == "ok":
            continue
        found.append((n, status, line))
        if opts["--strict"]:
            break
    if not opts["--quiet"]:
        for n, status, line in found:
            if as_json:
                print(json.dumps({"string": n, "status": status, "text": line}))
            else:
                print("getoh: string %d: %s - %s" % (n, status, line[:70]))
    if opts["--fix"] and not opts["--stdin"]:
        with open(paths[0] + ".fixed", "w", encoding="utf-8") as out:
            out.write("".join(f + "\n" for f in fixed))
    return 1 if any(s != "ok" for _, s, _ in found) else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
