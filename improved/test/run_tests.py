"""Tests that must fail to reproduce the main number (frozen note, section 5), plus a missing-input stop.
Usage: python3 test/run_tests.py <inputs folder>"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))
import run_all as ra  # noqa: E402
import stata_reader as sr  # noqa: E402


def main():
    inp = sys.argv[1]
    z = sr.open_package(os.path.join(inp, ra.ZIPNAME))
    d = sr.read_data(z)
    c3 = next(c for c in sr.parse_table1(z) if c["panel"] == "B" and c["col"] == 3)
    lines, ok_all = [], True

    def must_differ(name, r):
        nonlocal ok_all
        b, s = r["b"]["exp_fr"], r["se"]["exp_fr"]
        same = ra.fmt2(b) == "-0.58" and ra.fmt2(s) == "0.14"
        ok_all &= not same
        lines.append(f"{'PASS' if not same else 'FAIL'}\t{name} must not give -0.58 (0.14)\tgives {b:.4f} ({s:.4f})")

    must_differ("unweighted 2SLS, column 3 controls", ra.run_command(d, c3, weighted=False))
    must_differ("OLS without instruments, column 3 controls", ra.run_command(d, c3, force_ols=True))
    must_differ("instrument ex_exp_fr shuffled across rows", ra.run_command(d, c3, shuffle_instr="ex_exp_fr"))

    with tempfile.TemporaryDirectory() as empty:
        p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "..", "code", "run_all.py"), empty],
                           capture_output=True, text=True)
        stopped = p.returncode != 0 and "STOP: input missing" in (p.stderr + p.stdout)
        ok_all &= stopped
        lines.append(f"{'PASS' if stopped else 'FAIL'}\tmissing input stops with a clear message\t{(p.stderr + p.stdout).strip()[:120]}")

    print("\n".join(lines))
    print("ALL TESTS PASSED" if ok_all else "SOME TESTS FAILED")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
