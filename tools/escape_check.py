"""Every value written into an HTML attribute by the page scripts is escaped (OG-D85).

CodeQL flagged js/xss-through-dom: values read from the page's embedded JSON were placed in attributes
(data-n, class, id, style, href) without esc(), so a quote in the data could break out of the attribute.
Rule: each ${...} inside an attribute value in tools/tree-view.js (the script that renders register data) is esc(...) or encodeURIComponent(...), or is
provably not data: a loop index, a comparison or ternary of literals, a literal array indexed by the loop
index, or a number made with .toFixed(). Text between tags is escaped by the helpers and is not checked here.
Not covered: tools/home.js, whose attributes are SVG geometry computed from numbers.
Run: python tools/escape_check.py; --negative proves an unescaped attribute is caught."""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
ATTR = re.compile(r'([a-zA-Z-]+)="([^"`]*?)\$\{([^}]*)\}')
SAFE = [re.compile(p) for p in (
    r"^(esc|encodeURIComponent)\(",          # escaped
    r"^i$", r"^i === 0$", r"^i \? -?\d+ : -?\d+$",   # loop index and the usual tab attributes
    r'^\[("[a-z-]+",?\s*)+\]\[i\]$',           # a literal array picked by the loop index
    r'^.+ \? "[^"$`]*" : "[^"$`]*"$',           # a ternary between two literals
    r"\.toFixed\(\d\)$",                        # a number
)]


def findings(text, name="text"):
    out = []
    for m in ATTR.finditer(text):
        expr = m.group(3).strip()
        if not any(p.search(expr) for p in SAFE):
            out.append(f"{name}:{text.count(chr(10), 0, m.start()) + 1}: {m.group(1)}=\"…${{{expr[:50]}}}\" is not escaped")
    return out


def main():
    if "--negative" in sys.argv:
        bad = findings('x.innerHTML = `<b data-n="${x[0]}">`', "negative")
        ok = findings('x.innerHTML = `<b data-n="${esc(x[0])}" id="t-${i}" class="${["a","b"][i]}">`', "positive")
        if not bad or ok: sys.exit(f"escape negative: unescaped caught={bool(bad)}, safe forms passed={not ok}")
        print("escape negative: an unescaped attribute is caught and the safe forms pass"); return
    errs = []
    for f in [ROOT / "tools" / "tree-view.js"]:
        errs += findings(f.read_text(), f.relative_to(ROOT).as_posix())
    if errs: sys.exit("escape: " + "; ".join(errs[:15]) + (f" (+{len(errs) - 15} more)" if len(errs) > 15 else ""))
    print("escape: every value tools/tree-view.js writes into an HTML attribute is escaped or not data")


if __name__ == "__main__":
    main()
