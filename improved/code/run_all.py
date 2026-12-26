"""Faber (2020), "Robots and Reshoring: Evidence from Mexican Labor Markets": Table 1 in Python from the author's
prepared data set, and the paper's arithmetic from the preferred coefficient to about 270,000 jobs.

Usage: python3 code/run_all.py <inputs folder> [<output folder>]
The inputs folder must hold replication_package_faber20.zip (Mendeley Data, DOI 10.17632/9f59b854p6.1).
"""
import hashlib
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estimators as est  # noqa: E402
import stata_reader as sr  # noqa: E402

ZIPNAME = "replication_package_faber20.zip"
SHA256 = "6a21200e49b4d10ab815d4cd5019bbd43519c3c43aeababd518ba6cda442947f"
# Printed in the paper (manuscript of 20 May 2020): Table 1 Panel B column 3, and the magnitude passage of Section 5.4.
PAPER_MAIN = ("-0.58", "0.14", 3610, 1805)
PAPER_MEAN, PAPER_DECADE, PAPER_25Y, PAPER_POP, PAPER_JOBS = "0.30", "0.17", "0.43", 62e6, 270000
KEY = ["exp_dr", "exp_fr", "ex_exp_dr", "ex_exp_fr"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def expand(d, tokens):
    """Columns for a Stata varlist with i. factor variables (base = smallest level, as Stata)."""
    cols, names = [], []
    for t in tokens:
        if t.startswith("i."):
            v = t[2:]
            levels = sorted(d[v].dropna().unique())
            for lv in levels[1:]:
                cols.append((d[v] == lv).astype(float).to_numpy())
                names.append(f"{int(lv)}.{v}")
        else:
            cols.append(d[t].to_numpy(dtype=float))
            names.append(t)
    return cols, names


def base_vars(tokens):
    return [t[2:] if t.startswith("i.") else t for t in tokens]


def sample_mask(d, c):
    used = [c["dep"]] + c["endog"] + c["instr"] + base_vars(c["exog"]) + [c["cluster"]]
    if c["weight"]:
        used.append(c["weight"])
    m = d[used].notna().all(axis=1).to_numpy()
    if c["cond"]:
        cm = re.fullmatch(r"(\w+)\s*!=\s*([-\d.]+)", c["cond"])
        if not cm:
            raise SystemExit(f"STOP: condition not understood: {c['cond']}")
        m &= (d[cm.group(1)] != float(cm.group(2))).to_numpy()   # a missing value is != 0 in Stata too
    return m


def run_command(d, c, weighted=None, shuffle_instr=None, force_ols=False):
    m = sample_mask(d, c)
    s = d.loc[m]
    y = s[c["dep"]].to_numpy(dtype=float)
    use_w = c["weight"] if weighted is None else (c["weight"] if weighted else None)
    w = s[use_w].to_numpy(dtype=float) if use_w else np.ones(len(s))
    g = s[c["cluster"]].to_numpy()
    exog_cols, exog_names = expand(s, c["exog"])
    endog = [s[v].to_numpy(dtype=float) for v in c["endog"]]
    instr = [s[v].to_numpy(dtype=float) for v in c["instr"]]
    if shuffle_instr:
        rng = np.random.default_rng(20201226)
        k = c["instr"].index(shuffle_instr)
        instr[k] = rng.permutation(instr[k])
    Xex = np.column_stack(exog_cols)
    if c["fe"]:
        y = est.demean_by(y[:, None], g)[:, 0]
        Xex = est.demean_by(Xex, g)
        endog = [est.demean_by(v[:, None], g)[:, 0] for v in endog]
        instr = [est.demean_by(v[:, None], g)[:, 0] for v in instr]
        const, cname = [], []
    else:
        const, cname = [np.ones(len(s))], ["_cons"]
    is_iv = c["cmd"] in ("ivreg2", "xtivreg2") and not force_ols
    if is_iv:
        X = np.column_stack(endog + [Xex] + const)
        names = c["endog"] + exog_names + cname
        Z = np.column_stack(instr + [Xex] + const)
        znames = c["instr"] + exog_names + cname
        X, names, dropped = est.drop_collinear(X, names)
        Z, znames, _ = est.drop_collinear(Z, znames)
        b, se, n, G = est.tsls(y, X, Z, w, g)
    else:
        lead = endog if force_ols else []
        lead_names = c["endog"] if force_ols else []
        X = np.column_stack(lead + [Xex] + const)
        names = lead_names + exog_names + cname
        X, names, dropped = est.drop_collinear(X, names)
        b, se, n, G = est.ols(y, X, w, g, small=True, k_extra=1 if c["fe"] else 0)
    return dict(b=dict(zip(names, b)), se=dict(zip(names, se)), n=n, G=G, dropped=dropped, mask=m)


def agree_log(ours, printed):
    dec = len(printed.split(".")[1]) if "." in printed else 0
    if dec >= 6:
        return abs(ours - float(printed)) < 0.000005
    return round(ours, dec) == float(printed)


def fmt2(x):
    s = f"{x:.2f}"
    return "0.00" if s == "-0.00" else s


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: python3 code/run_all.py <inputs folder> [<output folder>]")
    inp = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
    zpath = os.path.join(inp, ZIPNAME)
    if not os.path.exists(zpath):
        raise SystemExit(f"STOP: input missing: {ZIPNAME} is not in the inputs folder. Get it from "
                         "https://data.mendeley.com/datasets/9f59b854p6/1 (DOI 10.17632/9f59b854p6.1).")
    h = sha256(zpath)
    if h != SHA256:
        raise SystemExit(f"STOP: {ZIPNAME} has sha256 {h}, expected {SHA256}.")
    os.makedirs(out, exist_ok=True)
    z = sr.open_package(zpath)
    d = sr.read_data(z)
    cmds = sr.parse_table1(z)
    logt = sr.parse_log_targets(z, len(cmds), set(KEY))
    tabs = {p: sr.parse_tab(z, p) for p in "ABCD"}

    checks, rows = [], ["panel\tcolumn\tcommand\tvariable\tcoef\tse\tN\tclusters\tlog_coef\tlog_se\ttab_coef\ttab_se"]
    results = {}

    def check(name, a, b, ok):
        checks.append(f"{'PASS' if ok else 'FAIL'}\t{name}\tours={a}\ttarget={b}")

    for c, lt in zip(cmds, logt):
        r = run_command(d, c)
        results[(c["panel"], c["col"])] = r
        tag = f"Table 1 Panel {c['panel']} col {c['col']} ({c['cmd']})"
        check(f"{tag}: N", r["n"], lt["n"], r["n"] == lt["n"])
        check(f"{tag}: clusters", r["G"], lt["g"], r["G"] == lt["g"])
        for v in KEY:
            if v not in r["b"]:
                continue
            lc, ls = lt["coefs"].get(v, ("", ""))
            tc, ts = ("", "")
            if v in tabs[c["panel"]]:
                tc, ts = tabs[c["panel"]][v][c["col"] - 1]
                tc = re.sub(r"\*", "", tc)
                ts = ts.strip("()")
            rows.append("\t".join(map(str, [c["panel"], c["col"], c["cmd"], v, f"{r['b'][v]:.7f}", f"{r['se'][v]:.7f}",
                                             r["n"], r["G"], lc, ls, tc, ts])))
            if lc:
                check(f"{tag}: {v} coefficient vs log", f"{r['b'][v]:.7f}", lc, agree_log(r["b"][v], lc))
                check(f"{tag}: {v} s.e. vs log", f"{r['se'][v]:.7f}", ls, agree_log(r["se"][v], ls))
            if tc:
                check(f"{tag}: {v} coefficient vs tab1{c['panel'].lower()}.txt", fmt2(r["b"][v]), tc, fmt2(r["b"][v]) == tc)
                check(f"{tag}: {v} s.e. vs tab1{c['panel'].lower()}.txt", fmt2(r["se"][v]), ts, fmt2(r["se"][v]) == ts)

    # Main number against the paper
    r = results[("B", 3)]
    b, s = r["b"]["exp_fr"], r["se"]["exp_fr"]
    main_ok = fmt2(b) == PAPER_MAIN[0] and fmt2(s) == PAPER_MAIN[1] and r["n"] == PAPER_MAIN[2] and r["G"] == PAPER_MAIN[3]
    checks.insert(0, f"{'PASS' if main_ok else 'FAIL'}\tMAIN Table 1 Panel B col 3, exposure to foreign robots: "
                     f"coef {b:.7f} (s.e. {s:.7f}), N {r['n']}, clusters {r['G']}\tours={fmt2(b)} ({fmt2(s)}) N={r['n']} G={r['G']}"
                     f"\ttarget={PAPER_MAIN[0]} ({PAPER_MAIN[1]}) N={PAPER_MAIN[2]} G={PAPER_MAIN[3]}")

    # Second check: the paper's arithmetic (Section 5.4)
    c3 = next(c for c in cmds if c["panel"] == "B" and c["col"] == 3)
    s3 = d.loc[r["mask"]]
    wts = s3[c3["weight"]].to_numpy(float)
    mean = float(np.average(s3["exp_fr"], weights=wts))
    sd = float(np.sqrt(np.average((s3["exp_fr"] - mean) ** 2, weights=wts) * len(s3) / (len(s3) - 1)))
    decade = -b * mean
    y25 = decade * 2.5
    jobs = y25 / 100 * PAPER_POP
    check("SECOND weighted mean of exp_fr (column 3 sample)", f"{mean:.4f}", PAPER_MEAN, f"{mean:.2f}" == PAPER_MEAN)
    check("SECOND points a decade = coef x mean", f"{decade:.4f}", PAPER_DECADE, f"{decade:.2f}" == PAPER_DECADE)
    check("SECOND points over 1990-2015 = x 2.5", f"{y25:.4f}", PAPER_25Y, f"{y25:.2f}" == PAPER_25Y)
    check("SECOND jobs = x 62 million / 100 (population as printed)", f"{jobs:,.0f}", f"about {PAPER_JOBS:,}",
          260000 <= jobs < 280000)
    checks.append(f"DIAGNOSTIC (on the miss above, added after the first run)\tours: coef x mean x 2.5 = {y25:.4f}, which rounds to "
                  f"{y25:.2f}; from the printed rounded figures, 0.17 x 2.5 = {float(PAPER_DECADE) * 2.5:.3f} and 0.58 x 0.30 x 2.5 = "
                  f"{0.58 * float(PAPER_MEAN) * 2.5:.3f}; the paper does not say which product it rounded")
    checks.append(f"INFO\tweighted s.d. of exp_fr (paper Section 6.3: 1.34)\tours={sd:.4f}")

    with open(os.path.join(out, "checks.txt"), "w") as f:
        f.write("\n".join(checks) + "\n")
        npass = sum(l.startswith("PASS") for l in checks)
        nfail = sum(l.startswith("FAIL") for l in checks)
        f.write(f"SUMMARY\t{npass} passed, {nfail} failed\n")
    with open(os.path.join(out, "table1.tsv"), "w") as f:
        f.write("\n".join(rows) + "\n")
    with open(os.path.join(out, "dropped_in_fe.txt"), "w") as f:
        for (p, col), rr in sorted(results.items()):
            if rr["dropped"]:
                f.write(f"Panel {p} col {col}: {' '.join(rr['dropped'])}\n")
    print(open(os.path.join(out, "checks.txt")).read().splitlines()[0])
    print(f"SUMMARY: {npass} passed, {nfail} failed (see {os.path.basename(out)}/checks.txt)")


if __name__ == "__main__":
    main()
