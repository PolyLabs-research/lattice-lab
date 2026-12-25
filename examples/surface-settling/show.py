"""Print results.json as tables: python examples/surface-settling/show.py"""

import json
from pathlib import Path

r = json.loads((Path(__file__).resolve().parent / "results.json").read_text())
for name in ("P1", "P2", "P3"):
    print(name, "held" if r[name]["held"] else "FAILED", "never settle:", r[name]["never_settle"])
    for x in sorted(r[name]["rows"], key=lambda x: -abs(x["z"]))[:8]:
        by = (
            x["by_size"]
            if "by_size" in x
            else f"slope {x['slope']:.1f}, torus {x['torus_slope']:.1f}"
        )
        print("  ", x["rule"][2], x["surface"], f"z {x['z']:.2f}", by)
print("edges against the torus")
for x in r["edges"]["rows"]:
    print("  ", x["rule"][2], x["surface"], f"z {x['z']:.2f}, {100 * x['relative']:+.1f}%")
print("P4: share of soups that settle at exactly the torus's time, L = 16, 32, 64, 128")
for k, v in r["P4"]["same"].items():
    if k.endswith("klein"):
        print("  ", k, v)
print("P7: Kelly's skewness, error, z")
for k, v in r["P7"]["shapes"].items():
    print("  ", k, f"{v['kelly']:.3f} {v['error']:.3f} {v['z']:.2f}")
print("closed hyperbolic: cells, median, share settled, and the nearest torus's median")
for k, v in r["closed_hyperbolic"].items():
    print("  ", k, [(q["cells"], q["median"], q["settled"], q["torus_median"]) for q in v])
