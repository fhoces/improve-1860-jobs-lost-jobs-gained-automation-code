"""Tests of the build (log/frozen.txt, T1 to T9; T1b, T10 and T11 added at the second check). Writes out/checks.txt.
usage: python3 test/test_build.py <full-size made-up inputs folder>"""
import copy, importlib, json, math, os, shutil, subprocess, sys, tempfile
import numpy as np
import pandas as pd
from scipy.optimize import fsolve

here = os.path.dirname(os.path.abspath(__file__))
code = os.path.join(here, "..", "code")
S0 = json.load(open(os.path.join(code, "settings.json")))
tempfile.tempdir = os.path.join(here, "..", ".tmp")
os.makedirs(tempfile.tempdir, exist_ok=True)
lines, failed = [], []


def check(name, ok, detail):
    lines.append(f"{'PASSED' if ok else 'FAILED'}\t{name}\t{detail}")
    if not ok:
        failed.append(name)


def load_module(plant=None):
    """Import adoption.py from a temporary copy, with one planted error (old, new) when given."""
    d = tempfile.mkdtemp()
    for f in ["adoption.py", "potential_438.py"]:
        shutil.copy(os.path.join(code, f), d)
    if plant:
        p = os.path.join(d, "adoption.py")
        t = open(p).read()
        assert t.count(plant[0]) == 1, f"planted text not found once: {plant[0][:40]}"
        open(p, "w").write(t.replace(plant[0], plant[1]))
    sys.path.insert(0, d)
    for m in ["adoption", "potential_438"]:
        sys.modules.pop(m, None)
    mod = importlib.import_module("adoption")
    sys.path.remove(d)
    return mod


# ---------- T1: toy case worked by hand ----------
OCC, ACT = "O*NET-SOC Code", "DWA ID"
toy = dict(
    oa=pd.DataFrame({OCC: ["11-1011.00"] * 2 + ["13-2011.00"] * 2, ACT: ["a1", "a2", "a1", "a3"], "Frequency": [5.0] * 4}),
    ratings=pd.DataFrame({ACT: ["a1", "a2", "a3"], "sensory_perception": [1, 0, 2], "cap_x": [1, 2, 2], "mobility": [0, 0, 0]}),
    tech=pd.DataFrame({"capability": ["sensory_perception", "cap_x", "mobility"], "level_today": [1, 1, 3]}),
    emp=pd.DataFrame({"OCC_CODE": ["11-1011", "13-2011"], "TOT_EMP": [100.0, 300.0], "H_MEAN": [40.0, 20.0]}),
    prog=pd.DataFrame({"capability": ["sensory_perception", "cap_x"], "level": [2, 2], "year_earliest": [2018, 2020], "year_latest": [2030, 2040]}),
    sols=pd.DataFrame({"solution": ["s1", "s2", "s3"], "years_to_launch": [2, 4, 6], "capability_1": ["sensory_perception", "sensory_perception", "cap_x"],
                       "capability_2": [None, "cap_x", None], "capability_3": [None, None, None]}),
    wages=pd.DataFrame({"country": ["United States", "Country A"], "wage_level_vs_us": [1.0, 1.5], "wage_cagr_2016_2030": [0.0, 0.0]}),
)
ST = copy.deepcopy(S0)
ST["hardware_capabilities"] = ["sensory_perception", "mobility"]


def F_hand(t, t50, t90):
    """Bass curve with p, q found by solving F(t50)=0.5, F(t90)=0.9 directly (not the code's route)."""
    F = lambda t, p, q: (1 - math.exp(-(p + q) * t)) / (1 + q / p * math.exp(-(p + q) * t))
    p, q = fsolve(lambda v: [F(t50, *v) - 0.5, F(t90, *v) - 0.9], [0.01, 0.3], xtol=1e-12)
    return F(t, p, q) if t >= 0 else 0.0


# By hand. Percentiles: sensory {2,4} -> 2.5 / 3.5; cap_x {4,6} -> 4.5 / 5.5. Every activity needs cap_x -> D = 4.5 / 5.5.
# Earliest: T a1 2016, a2 2020, a3 max(2018, 2020) = 2020 -> S 2020.5, 2024.5, 2024.5. Highest wage of a1 and a2: 40 x 1.5 = 60,
# of a3: 20 x 1.5 = 30. a1 and a3 hardware (sensory > 0), a2 software. Costs 0.2 x 60 = 12 and 0.2 x 30 = 6 are below every wage,
# a2 costs 0: E = S. Adoption by 2030: a1 9.5 years, a2 and a3 5.5 years.
# Latest: T a1 2016, a2 and a3 2040 -> S 2021.5, 2045.5, 2045.5. a1 cost 0.7 x 60 = 42 above both wages; it falls 16 percent a
# year: E = 2021.5 + ln(40/42)/ln(0.84) in occupation 1 and 2021.5 + ln(20/42)/ln(0.84) in occupation 2. a2 and a3: none by 2030.
# Every activity has 1,040 hours (equal frequencies, two activities). Total hours 400 x 2,080.
Fe = lambda t: F_hand(t, 5, 8)
Fl = lambda t: F_hand(t, 16, 28)
E1 = 2021.5 + math.log(40 / 42) / math.log(0.84)
E2 = 2021.5 + math.log(20 / 42) / math.log(0.84)
hand_e = (100 * 1040 * (Fe(9.5) + Fe(5.5)) + 300 * 1040 * (Fe(9.5) + Fe(5.5))) / (400 * 2080)
hand_l = (100 * 1040 * Fl(2030 - E1) + 300 * 1040 * Fl(2030 - E2)) / (400 * 2080)
hand = {"earliest": hand_e, "latest": hand_l, "midpoint": (hand_e + hand_l) / 2}


def toy_run(mod, s=ST):
    res, _ = mod.chain(toy["oa"], toy["ratings"], toy["tech"], toy["emp"], toy["prog"], toy["sols"], toy["wages"], s)
    return {k: res[k]["share"] for k in ["earliest", "latest", "midpoint"]}


def toy_ok(got):
    return all(abs(got[k] - hand[k]) < 1e-9 for k in hand)


mod = load_module()
got = toy_run(mod)
for k in hand:
    check(f"T1 toy {k}", abs(got[k] - hand[k]) < 1e-9, f"code {got[k]:.10f} hand {hand[k]:.10f}")

# ---------- T2 to T5: planted errors must make T1 fail ----------
plants = {
    "T2 min over capabilities": ("y = max(y, float(prog[(c, r)]))", "y = float(prog[(c, r)]) if y == float(base) else min(y, float(prog[(c, r)]))"),
    "T3 adoption clock at the solution year": ("bass(target - np.where(np.isfinite(E), E, 0), p, q)", 'bass(target - d["S"].to_numpy(), p, q)'),
    "T4 hardware rule all instead of any": ("[hw].gt(0).any(axis=1)", "[hw].gt(0).all(axis=1)"),
    "T5 plain mean over occupations": ('share_auto = (d["emp"] * d["hours"] * d["adopted"]).sum() / tot',
                                       'share_auto = (d.assign(x=d["hours"] * d["adopted"]).groupby(OCC)["x"].sum() / d.groupby(OCC)["hours"].sum()).mean()'),
}
for name, pl in plants.items():
    g = toy_run(load_module(pl))
    check(f"{name}: T1 fails", not toy_ok(g), f"planted earliest {g['earliest']:.6f} latest {g['latest']:.6f} vs hand {hand['earliest']:.6f} {hand['latest']:.6f}")

# ---------- T1b (added at the second check): the toy case with wage growth, US 2 and Country A 5 percent a year ----------
# Earliest: every cost stays below every wage (largest 0.2 x 60 x 1.05^4.5 = 15.0 against at least 20): same as T1.
# Latest, a1: S = 2021.5, initial cost 0.7 x 40 x 1.5 x 1.05^5.5 (highest wage at S), falls 16 percent a year; the US wage
# of each occupation grows 2 percent a year from 2016. Parity: E = S + ln(c0 / (w x 1.02^5.5)) / ln(1.02 / 0.84).
toy_g = dict(toy, wages=pd.DataFrame({"country": ["United States", "Country A"], "wage_level_vs_us": [1.0, 1.5],
                                      "wage_cagr_2016_2030": [0.02, 0.05]}))
c0g = 0.7 * 40 * 1.5 * 1.05 ** 5.5
Eg = lambda w: 2021.5 + max(0.0, math.log(c0g / (w * 1.02 ** 5.5)) / math.log(1.02 / 0.84))
hand_g = {"earliest": hand_e, "latest": (100 * 1040 * Fl(2030 - Eg(40)) + 300 * 1040 * Fl(2030 - Eg(20))) / (400 * 2080)}


def toy_g_run(mod):
    res, _ = mod.chain(*[toy_g[k] for k in ["oa", "ratings", "tech", "emp", "prog", "sols", "wages"]], ST)
    return {k: res[k]["share"] for k in hand_g}


got = toy_g_run(mod)
for k in hand_g:
    check(f"T1b toy with wage growth {k}", abs(got[k] - hand_g[k]) < 1e-9, f"code {got[k]:.10f} hand {hand_g[k]:.10f}")
plants_g = {
    "T10 initial cost priced with 2016 wages": ("country_max(t0)", "country_max(np.full(len(d), float(base)))"),
    "T11 US wage held at its 2016 level": ('wage_S = w0 * (1 + g_us) ** (d["S"].to_numpy() - base)', 'g_us = 0.0\n        wage_S = w0'),
}
for name, pl in plants_g.items():
    g = toy_g_run(load_module(pl))
    check(f"{name}: T1b fails", any(abs(g[k] - hand_g[k]) >= 1e-9 for k in hand_g),
          f"planted latest {g['latest']:.6f} vs hand {hand_g['latest']:.6f}")

# ---------- T6: Bass fit reproduces the printed anchors ----------
for t50, t90 in [(5, 8), (16, 28)]:
    p, q = mod.bass_fit(t50, t90)
    a, b = float(mod.bass(t50, p, q)), float(mod.bass(t90, p, q))
    check(f"T6 Bass {t50}/{t90} years", abs(a - 0.5) < 1e-9 and abs(b - 0.9) < 1e-9, f"F({t50}) {a:.12f} vs 0.5; F({t90}) {b:.12f} vs 0.9")
bad = load_module(("return s / (1 + r), s * r / (1 + r)", "return s * r / (1 + r), s / (1 + r)"))
p, q = bad.bass_fit(5, 8)
check("T6 planted p and q swapped: fails", abs(float(bad.bass(5, p, q)) - 0.5) > 1e-6, f"F(5) {float(bad.bass(5, p, q)):.6f} vs 0.5")

# ---------- T7: midpoint rule against Exhibit 3 (printed values, read off the chart; test only) ----------
ex3 = {"India": (0, 9, 19), "Mexico": (0, 13, 26), "China": (0, 16, 31), "United States": (3, 23, 44), "Germany": (2, 24, 47), "Japan": (1, 26, 52)}
worst = max(abs(m - mod.midpoint(e, l, "average_of_shares")) for l, m, e in ex3.values())
check("T7 midpoint = (earliest + latest)/2, six bars of Exhibit 3, bound 1", worst <= 1, f"largest gap {worst} vs bound 1")
worst_half = max(abs(m - e / 2) for l, m, e in ex3.values())
check("T7 variant midpoint = earliest/2 fails (bound 0.75)", worst_half > 0.75, f"largest gap {worst_half} vs bound 0.75")

# ---------- T8: limit case equals row 438's technical potential ----------
full = sys.argv[1]
d = {f: pd.read_csv(os.path.join(full, f), dtype={OCC: str, ACT: str, "OCC_CODE": str}) for f in
     ["occupation_activity.csv", "activity_capability.csv", "capability_tech_level.csv", "occupation_employment.csv",
      "capability_progression.csv", "solutions.csv", "country_wages.csv"]}
prog9, sols0 = d["capability_progression.csv"].copy(), d["solutions.csv"].copy()
prog9[["year_earliest", "year_latest"]] = 9999
sols0["years_to_launch"] = 0
SL = copy.deepcopy(S0)
SL["adoption_curve"] = "instant"
for sc in SL["scenarios"].values():
    sc["hardware_cost_share"] = sc["software_cost_share"] = 0.0
res, _ = mod.chain(d["occupation_activity.csv"], d["activity_capability.csv"], d["capability_tech_level.csv"], d["occupation_employment.csv"],
                   prog9, sols0, d["country_wages.csv"], SL)
pot, _ = sys.modules["potential_438"].potential(d["occupation_activity.csv"], d["activity_capability.csv"], d["capability_tech_level.csv"],
                                                d["occupation_employment.csv"], S0["potential_438"])
check("T8 limit case = row 438 potential", abs(res["earliest"]["share"] - pot["share"]) < 1e-12 and abs(res["latest"]["share"] - pot["share"]) < 1e-12,
      f"limit {res['earliest']['share']:.12f} / {res['latest']['share']:.12f} vs 438 {pot['share']:.12f}")

# ---------- stops ----------
try:
    mod.chain(toy["oa"], toy["ratings"], toy["tech"], toy["emp"], toy["prog"].iloc[:1], toy["sols"], toy["wages"], ST)
    check("stop: missing timeline row", False, "no stop")
except mod.InputError as e:
    check("stop: missing timeline row", True, str(e))
try:
    mod.chain(toy["oa"], toy["ratings"], toy["tech"], toy["emp"], toy["prog"], toy["sols"].iloc[:1], toy["wages"], ST)
    check("stop: capability with no solution", False, "no stop")
except mod.InputError as e:
    check("stop: capability with no solution", True, str(e))

# ---------- T9: full size end to end, and a missing file ----------
tmp = tempfile.mkdtemp()
r = subprocess.run([sys.executable, os.path.join(code, "run_all.py"), full, os.path.join(tmp, "out")], capture_output=True, text=True)
check("T9 full-size made-up run", r.returncode == 0 and "midpoint" in r.stdout, r.stdout.splitlines()[3].strip() if r.returncode == 0 else r.stderr[-200:])
part = os.path.join(tmp, "part")
shutil.copytree(full, part)
os.remove(os.path.join(part, "solutions.csv"))
r = subprocess.run([sys.executable, os.path.join(code, "run_all.py"), part, os.path.join(tmp, "o2")], capture_output=True, text=True)
check("T9 missing input stops", r.returncode != 0 and "STOP: input files missing" in r.stderr, "STOP, files missing: " + r.stderr.strip().split(": ")[-1])

out = os.path.join(here, "..", "out")
os.makedirs(out, exist_ok=True)
open(os.path.join(out, "checks.txt"), "w").write("result\tcheck\tdetail\n" + "\n".join(lines) + "\n")
print("\n".join(lines))
print(f"{len(lines) - len(failed)} of {len(lines)} passed")
shutil.rmtree(tempfile.tempdir, ignore_errors=True)
sys.exit(1 if failed else 0)
