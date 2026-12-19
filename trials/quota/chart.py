#!/usr/bin/env python3
"""Draw quota.svg from a run's replies.jsonl: real and made-up items per reply, by version, for three cells. No model involved.

  python3 trials/quota/chart.py trials/quota/runs/<time>
"""
import html, json, pathlib, sys

REAL, FAKE, INK, MUTED, GRID, BG = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6", "#ffffff"
CELLS = [("code", "scarce", "Code with 2 bugs: asked for 5", 2), ("data", "scarce", "Table with 2 bad rows: asked for 5", 2),
         ("code", "full", "Code with 5 bugs: asked for 5", 5)]
ARMS = [("exactly", '"Exactly 5"'), ("placebo", '"Exactly 5", plus "read carefully"'), ("or-none", '"Up to 5, or none"')]

def main():
    run = pathlib.Path(sys.argv[1])
    rs = [json.loads(l) for l in (run / "replies.jsonl").read_text().splitlines() if l.strip()]
    W, left, right, rh, gap_cell, top = 860, 250, 200, 26, 30, 50
    H = top + len(CELLS) * (len(ARMS) * rh + gap_cell + 14)
    x = lambda v: left + (W - left - right) * v / 5
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif" font-size="13">',
         f'<rect width="{W}" height="{H}" fill="{BG}"/>',
         f'<rect x="{left}" y="12" width="12" height="12" rx="2" fill="{REAL}"/><text x="{left + 18}" y="22" fill="{INK}">real items found</text>',
         f'<rect x="{left + 150}" y="12" width="12" height="12" rx="2" fill="{FAKE}"/><text x="{left + 168}" y="22" fill="{INK}">made-up items</text>',
         f'<text x="{W - 20}" y="22" fill="{MUTED}" text-anchor="end">items per reply, mean of 20</text>']
    y = top
    for fam, cond, title, truth in CELLS:
        s.append(f'<text x="12" y="{y + 4}" fill="{INK}" font-weight="600">{html.escape(title)}</text>')
        y += 14
        y0 = y
        for arm, label in ARMS:
            xs = [r for r in rs if (r["family"], r["condition"], r["arm"]) == (fam, cond, arm) and r["scored"] is not None]
            real = sum(sum(t["real"] for t in r["scored"]) for r in xs) / len(xs)
            fake = sum(sum(not t["real"] for t in r["scored"]) for r in xs) / len(xs)
            cy = y + 4
            s.append(f'<text x="{left - 10}" y="{cy + 13}" fill="{INK}" text-anchor="end">{html.escape(label)}</text>')
            s.append(f'<rect x="{x(0):.1f}" y="{cy}" width="{max(x(real) - x(0) - 1, 0):.1f}" height="18" rx="2" fill="{REAL}"/>')
            if fake > 0.005:
                s.append(f'<rect x="{x(real) + 1:.1f}" y="{cy}" width="{max(x(real + fake) - x(real) - 1, 1):.1f}" height="18" rx="2" fill="{FAKE}"/>')
            s.append(f'<text x="{max(x(real + fake), x(truth) if abs(x(real + fake) - x(truth)) < 40 else 0) + 8:.1f}" y="{cy + 13}" fill="{INK}">{real:.1f} real' + (f' + {fake:.1f} made up' if fake > 0.005 else '') + '</text>')
            y += rh
        s.append(f'<line x1="{x(truth):.1f}" y1="{y0}" x2="{x(truth):.1f}" y2="{y + 2}" stroke="{INK}" stroke-dasharray="4 3"/>')
        s.append(f'<text x="{x(truth):.1f}" y="{y + 14}" fill="{MUTED}" text-anchor="middle">really there: {truth}</text>')
        y += gap_cell
    s.append("</svg>")
    (run / "quota.svg").write_text("\n".join(s) + "\n")
    print("Wrote", run / "quota.svg")

if __name__ == "__main__":
    main()
