"""One command: python3 code/run_all.py <inputs folder> [<out folder>] [<settings file>]"""
import json, os, sys
import pandas as pd

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from adoption import chain, InputError  # noqa: E402

FILES = ["occupation_activity.csv", "activity_capability.csv", "capability_tech_level.csv", "occupation_employment.csv",
         "capability_progression.csv", "solutions.csv", "country_wages.csv"]
TYPES = {"O*NET-SOC Code": str, "DWA ID": str, "OCC_CODE": str}


def load(inp):
    missing = [f for f in FILES if not os.path.exists(os.path.join(inp, f))]
    if missing:
        sys.exit(f"STOP: input files missing in {inp}: {missing}")
    return [pd.read_csv(os.path.join(inp, f), dtype=TYPES) for f in FILES]


def main(inp, out, settings):
    s = json.load(open(settings))
    try:
        res, detail = chain(*load(inp), s)
    except InputError as e:
        sys.exit(f"STOP: {e}")
    os.makedirs(out, exist_ok=True)
    rows = []
    for name in ["earliest", "latest"]:
        g = detail[name].assign(w=lambda x: x["emp"] * x["hours"])
        g = g.assign(auto=g["w"] * g["adopted"]).groupby("O*NET-SOC Code")[["w", "auto"]].sum()
        rows.append((g["auto"] / g["w"]).rename(f"share_{name}"))
    pd.concat(rows, axis=1).to_csv(os.path.join(out, "by_occupation.csv"))
    with open(os.path.join(out, "result.txt"), "w") as f:
        f.write(f"share of US work hours automated by {s['target_year']} (employee weighted)\n")
        for name in ["earliest", "latest", "midpoint"]:
            f.write(f"  {name}: {res[name]['share']:.6f}\n")
        for name in ["earliest", "latest"]:
            r = res[name]
            f.write(f"{name}: Bass p={r['p']:.6f} q={r['q']:.6f}; activities with a solution by {s['target_year']}: "
                    f"{r['activities_solution_by_target']}; occupation-activity pairs economically feasible: "
                    f"{r['pairs_feasible_by_target']} of {r['pairs']}\n")
        for k, v in res["_counts"].items():
            f.write(f"{k}: {v}\n")
    with open(os.path.join(out, "choices.tsv"), "w") as f:
        f.write("switch\tvalue\tplace\n")
        for k, v in s.items():
            if not k.startswith("_"):
                f.write(f"{k}\t{json.dumps(v)}\t{s['_places'][k]}\n")
        for k, (v, place) in s.get("_fixed", {}).items():
            f.write(f"{k}\t{v}\t{place}\n")
    print(open(os.path.join(out, "result.txt")).read(), end="")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python3 code/run_all.py <inputs folder> [<out folder>] [<settings file>]")
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "..", "out"),
         sys.argv[3] if len(sys.argv) > 3 else os.path.join(here, "settings.json"))
