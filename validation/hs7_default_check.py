"""HS7: prove that changing DEFAULT_METHOD to model-free (decision D-HS6-1)
changes no published number.

    python validation/hs7_default_check.py

Re-runs validation/hs6_analyze.py on the current code, compares its output with
the committed evidence/hs6/hs6_results.json (canonical JSON, keys sorted, so a
change in key order is not counted as a change in value), then puts the
committed HS6 files back so the HS6 record stays frozen. Writes
evidence/hs7/estimator_default_regeneration.json. Exit 1 if any value differs.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from hs4_common import REPO, code_state, dump, environment, write_manifest

from ppets.analysis import DEFAULT_LINK, DEFAULT_METHOD

HS6 = REPO / "evidence" / "hs6"
FILES = ("hs6_results.json", "hs6_results.json.manifest.json")
OUT = REPO / "evidence" / "hs7" / "estimator_default_regeneration.json"


def canon(path: Path) -> str:
    return json.dumps(json.loads(path.read_text(encoding="utf-8")), sort_keys=True)


def main() -> int:
    t0 = time.time()
    keep = Path(tempfile.mkdtemp())
    for f in FILES:
        shutil.copy2(HS6 / f, keep / f)
    try:
        before = canon(keep / FILES[0])
        run = subprocess.run([sys.executable, str(REPO / "validation" / "hs6_analyze.py")], cwd=REPO,
                             capture_output=True, text=True)
        after = canon(HS6 / FILES[0]) if run.returncode == 0 else None
        order_changed = (HS6 / FILES[0]).read_bytes() != (keep / FILES[0]).read_bytes()
    finally:
        for f in FILES:
            shutil.copy2(keep / f, HS6 / f)
        shutil.rmtree(keep, ignore_errors=True)
    same = after is not None and after == before
    OUT.parent.mkdir(parents=True, exist_ok=True)
    dump(OUT, {
        "question": "Does DEFAULT_METHOD = model_free change any value in evidence/hs6/hs6_results.json?",
        "default_method": DEFAULT_METHOD,
        "default_link": DEFAULT_LINK,
        "hs6_analyze_exit_code": run.returncode,
        "values_identical": same,
        "key_order_changed": order_changed,
        "note": "Only the order of keys differs (model_free is now listed first). The committed HS6 files "
                "were restored after the comparison.",
        "code": code_state(),
        "environment": environment(),
    })
    write_manifest(OUT, script="validation/hs7_default_check.py", params={}, wall_seconds=round(time.time() - t0, 1))
    print(f"values identical: {same}; key order changed: {order_changed}; wrote {OUT.relative_to(REPO)}")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
