#!/usr/bin/env python3
"""Validate profiles.json/methods.json: JSON shape, duplicate ids,
and that every syms file referenced by a profile exists in syms/.
Profiles whose syms table lives in the app repo (ko-syms-*.txt) are
reported as warnings, not failures."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return json.load(f)
def main():
    profiles = load("profiles.json")["profiles"]
    load("methods.json")
    errors, warnings = [], []
    seen_id, seen_rel = set(), set()
    for p in profiles:
        pid, rel = p.get("id","?"), p.get("release","?")
        if pid in seen_id: errors.append(f"duplicate id: {pid}")
        if rel in seen_rel: warnings.append(f"duplicate release (ok if version differs): {rel} ({pid})")
        seen_id.add(pid); seen_rel.add(rel)
        for method, path in (p.get("syms") or {}).items():
            if not path.startswith("syms/"):
                continue
            if not os.path.exists(os.path.join(ROOT, path)):
                # Full syms tables live in the app repo (assets/syms);
                # only the small <release>.profile companions live here.
                if path.endswith(".ko-syms.txt") or "-android" in path:
                    warnings.append(f"{pid} [{method}] syms table lives in app repo: {path}")
                else:
                    errors.append(f"{pid} [{method}] missing syms file: {path}")
    for w in warnings: print(f"WARN: {w}")
    for e in errors: print(f"ERROR: {e}")
    print(f"profiles={len(profiles)} errors={len(errors)} warnings={len(warnings)}")
    return 1 if errors else 0
if __name__ == "__main__":
    sys.exit(main())
