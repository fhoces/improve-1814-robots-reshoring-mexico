"""Read the author's package from the zip: the data, the Table 1 commands of the do-file, and the targets in the
log and the result files. Nothing of the author's code is typed here: commands and variable lists are parsed."""
import io
import re
import zipfile

import numpy as np
import pandas as pd

ROOT = "replication_package_faber20/"
DATA = ROOT + "01-final_data/cz_stacked.dta"
DOFILE = ROOT + "02-do_files/01-reg_cz_stacked.do"
LOG = ROOT + "04-logs/01-reg_cz_stacked.log"
TABS = {p: ROOT + f"03-results/tab1{p.lower()}.txt" for p in "ABCD"}


def open_package(zpath):
    return zipfile.ZipFile(zpath)


def read_data(z):
    with z.open(DATA) as f:
        d = pd.read_stata(io.BytesIO(f.read()), convert_categoricals=False)
    # Stata computes in double from the stored float values: an exact float32 -> float64 widening.
    for c in d.columns:
        if d[c].dtype == np.float32:
            d[c] = d[c].astype(np.float64)
    return d


def _text(z, name):
    return z.read(name).decode("latin-1")


def parse_table1(z):
    """Return the list of Table 1 commands as dicts, in do-file order, with the panel letter."""
    src = _text(z, DOFILE)
    locals_ = dict(re.findall(r'^local\s+(\w+)\s+"([^"]*)"', src, flags=re.M))
    lines = src.splitlines()
    # Section headers are framed by dashed comment lines (the file's opening comment also lists "Table 1").
    def header(i):
        return i > 0 and lines[i - 1].startswith("*-") and re.match(r"^\*\s*Table \w", lines[i])
    start = next(i for i in range(len(lines)) if header(i) and re.match(r"^\*\s*Table 1\s*$", lines[i]))
    end = next(i for i in range(start + 1, len(lines)) if header(i))
    cmds, panel = [], None
    for l in lines[start:end]:
        m = re.match(r"^\*\s*([A-D])\.\s", l)
        if m:
            panel = m.group(1)
            continue
        m = re.match(r"^(reg|xtreg|ivreg2|xtivreg2)\s+(.*)$", l.strip())
        if not m:
            continue
        cmd, rest = m.groups()
        rest = re.sub(r"`(\w+)'", lambda mm: locals_[mm.group(1)], rest)
        body, _, opts = rest.partition(",")
        wm = re.search(r"\[w=(\w+)\]", body)
        weight = wm.group(1) if wm else None
        body = re.sub(r"\[w=\w+\]", "", body)
        cond = None
        im = re.search(r"\bif\s+(.*)$", body)
        if im:
            cond = im.group(1).strip()
            body = body[: im.start()]
        endog, instr = [], []
        pm = re.search(r"\(([^)]*)=([^)]*)\)", body)
        if pm:
            endog, instr = pm.group(1).split(), pm.group(2).split()
            body = body[: pm.start()] + " " + body[pm.end():]
        toks = body.split()
        cm = re.search(r"cluster\((\w+)\)", opts)
        cmds.append(dict(panel=panel, cmd=cmd, dep=toks[0], endog=endog, instr=instr, exog=toks[1:],
                         weight=weight, cond=cond, cluster=cm.group(1) if cm else None,
                         fe=bool(re.search(r"\bfe\b", opts)), col=None))
    for p in "ABCD":
        k = 1
        for c in cmds:
            if c["panel"] == p:
                c["col"] = k
                k += 1
    return cmds


def parse_log_targets(z, n_cmds, names):
    """For the first n_cmds estimation commands of the log (Table 1 comes first), read the printed coefficient and
    standard error of each name in `names`, N, and the number of clusters."""
    lines = _text(z, LOG).splitlines()
    starts = [i for i, l in enumerate(lines) if re.match(r"^\. (reg|xtreg|ivreg2|xtivreg2)\s", l)]
    out = []
    for j in range(n_cmds):
        a = starts[j]
        b = starts[j + 1] if j + 1 < len(starts) else len(lines)
        block = lines[a:b]
        coefs = {}
        for l in block:
            m = re.match(r"^\s*(\w+)\s+\|\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+([\d.]+)", l)
            if m and m.group(1) in names and m.group(1) not in coefs:
                coefs[m.group(1)] = (m.group(2), m.group(3))
        n = g = None
        for l in block:
            m = re.search(r"Number of obs\s+=\s+([\d,]+)", l)
            if m and n is None:
                n = int(m.group(1).replace(",", ""))
            m = re.search(r"(?:adjusted for|Number of clusters \(cz\) =)\s+([\d,]+)", l)
            if m and g is None:
                g = int(m.group(1).replace(",", ""))
        out.append(dict(coefs=coefs, n=n, g=g, first_line=block[0]))
    return out


def parse_tab(z, panel):
    """Two-decimal table written by outreg2: dict var -> list of (coef, se) strings by column."""
    rows = _text(z, TABS[panel]).splitlines()
    res = {}
    for i, l in enumerate(rows):
        parts = l.split("\t")
        if parts and parts[0] and i + 1 < len(rows) and rows[i + 1].startswith("\t("):
            ses = rows[i + 1].split("\t")[1:]
            res[parts[0]] = list(zip(parts[1:], ses))
    return res
