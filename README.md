# getoh

getoh grew out of a script I kept copying between projects to handle indent guard in text strings.

getoh: compact text utility for indent guard (python)


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about indent guard
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/fehoz/getoh/releases) and [wiki](https://github.com/fehoz/getoh/wiki)

## Why

The tool exists because the longest common subsequence is quadratic in time without pruning. A related trap is that a similarity ratio needs a stated denominator to be comparable.

## Install

```sh
pip install git+https://github.com/fehoz/getoh
```

No runtime dependencies. Tested with Python 3.10+.

## Usage

```sh
python3 src/main.py input.txt
```

Or from code:

```python
from main import run

status = run(["--fix", "data.text"])
print(status)
```

Exit status is 0 when every string passes, 1 when something needs attention, 2 on bad input.

## Options

| Flag | What it does |
|---|---|
| `--quiet` | print nothing, only set the exit code |
| `--report json` | print findings as one JSON object per line |
| `--stdin` | read from standard input instead of a file |
| `--strict` | fail on the first problem instead of collecting all of them |

## Edge cases it handles

- Whitespace includes more than space and tab in Unicode.
- Case folding is not the same as lowercasing for some scripts.
- Grapheme clusters, not code points, are what users see as characters.
- Unicode normalization (NFC vs NFD) changes byte-level comparisons.

## FAQ

**What about very large inputs?**
It streams strings where the format allows, so memory stays roughly flat.

**Is the output stable?**
Yes. Findings are sorted, so two runs over the same input produce identical output.

**Why not use a bigger library?**
Use one if you already depend on it. This is for scripts and CI jobs where a single file is easier to audit.

**Can it run in CI?**
Yes. The exit codes are the contract; `--report json` gives machine-readable details.


## Limitations

It favours predictable behaviour over speed on pathological inputs.

## Contributing

Issues with a minimal failing input are the most useful kind of report.

## Background

The longest common subsequence is quadratic in time without pruning. A similarity ratio needs a stated denominator to be comparable. Whitespace includes more than space and tab in Unicode. Case folding is not the same as lowercasing for some scripts. Grapheme clusters, not code points, are what users see as characters. Unicode normalization (NFC vs NFD) changes byte-level comparisons.

## Example report

```
getoh: string 1: fix - the longest common subsequence is quadratic in time without 
getoh: string 2: ok - a similarity ratio needs a stated denominator to be comparab
getoh: string 3: fix - whitespace includes more than space and tab in Unicode
getoh: string 4: warn - case folding is not the same as lowercasing for some scripts
getoh: string 5: ok - grapheme clusters, not code points, are what users see as ch
getoh: string 6: warn - Unicode normalization (NFC vs NFD) changes byte-level compar
getoh: string 7: warn - the longest common subsequence is quadratic in time without 
getoh: string 8: ok - a similarity ratio needs a stated denominator to be comparab
```

## Testing

The test suite feeds each edge case above through the main.py entry point and compares the report byte for byte with a stored expectation. Add a fixture and an expected report for every bug you fix.

## Design choices

Defaults are strict; flags relax them. Errors go to stderr and findings to stdout. Findings are sorted so output is stable.

## Changelog

- 0.1.0: first release.
