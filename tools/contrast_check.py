#!/usr/bin/env python3
"""Verify AloBaNghe design-token contrast against spec 03 section 3.2 targets.

Pure stdlib. Computes WCAG 2.1 relative luminance and contrast ratios from the token
values actually used by the app theme, for BOTH light and dark schemes.
Targets: >=7:1 transcript/labels, >=4.5:1 critical text, >=3:1 focus/control boundary.
"""
import sys

# Spec 03 section 3.2, mirrored by app/src/main/java/vn/alobanghe/poc/ui/theme/Tokens.kt
TOKENS = {
    "light": {"surface.base": "#FFFFFF", "text.primary": "#111827", "surface.other": "#EAF2FF",
              "text.other": "#10243D", "surface.owner": "#F1F5F9", "text.owner": "#263241",
              "action.start": "#075985", "action.stop": "#B91C1C", "action.secondary": "#166534",
              "border.focus": "#0369A1", "on.action": "#FFFFFF"},
    "dark":  {"surface.base": "#111111", "text.primary": "#FAFAFA", "surface.other": "#202D43",
              "text.other": "#FFFFFF", "surface.owner": "#242424", "text.owner": "#F5F5F5",
              "action.start": "#075985", "action.stop": "#B91C1C", "action.secondary": "#166534",
              "border.focus": "#FDE047", "on.action": "#FFFFFF"},
}

# (foreground, background, minimum ratio, what it is)
PAIRS = [
    ("text.other",   "surface.other", 7.0, "transcript OTHER/UNKNOWN (primary)"),
    ("text.owner",   "surface.owner", 7.0, "transcript OWNER (secondary)"),
    ("text.primary", "surface.base",  7.0, "general content"),
    ("text.owner",   "surface.base",  4.5, "status / speaker label on base"),
    ("on.action",    "action.start",  4.5, "primary action label"),
    ("on.action",    "action.stop",   4.5, "stop action label"),
    ("on.action",    "action.secondary", 4.5, "secondary action label"),
    ("border.focus", "surface.base",  3.0, "focus outline vs background"),
]

def _channel(v):
    c = v / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

def luminance(hex_colour):
    h = hex_colour.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)

def ratio(fg, bg):
    a, b = luminance(fg), luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)

def main():
    failures = []
    for scheme, tokens in TOKENS.items():
        print(f"[{scheme}]")
        for fg, bg, minimum, label in PAIRS:
            r = ratio(tokens[fg], tokens[bg])
            ok = r >= minimum
            if not ok:
                failures.append((scheme, fg, bg, r, minimum, label))
            print(f"  {'PASS' if ok else 'FAIL'}  {r:5.2f}:1  (>= {minimum}:1)  "
                  f"{fg} on {bg}  -- {label}")
    print()
    if failures:
        print(f"CONTRAST CHECK: FAIL ({len(failures)} pair(s) below target)", file=sys.stderr)
        for scheme, fg, bg, r, m, label in failures:
            print(f"  {scheme}: {fg} on {bg} = {r:.2f}:1, needs {m}:1 ({label})", file=sys.stderr)
        sys.exit(2)
    print("CONTRAST CHECK: PASS")
    print("NOT VERIFIED: as-rendered colour on the physical device, theme application, "
          "or any UX-G04 accessibility audit. This checks token values only.")

if __name__ == "__main__":
    main()
