"""Least squares and two-stage least squares with analytic weights and clustered standard errors,
written to follow Stata's reg, xtreg fe, ivreg2 and xtivreg2 fe as used in the author's do-file.
Plain numpy; no statistics package is needed."""
import numpy as np


def drop_collinear(X, names, tol=1e-9):
    """Keep columns in order, dropping any column that is (numerically) a combination of the kept ones,
    as Stata omits a collinear regressor. Returns the kept matrix, kept names, dropped names."""
    kept, dropped = [], []
    Q = np.zeros((X.shape[0], 0))
    for j in range(X.shape[1]):
        v = X[:, j].astype(float)
        nv = np.linalg.norm(v)
        if nv == 0:
            dropped.append(names[j])
            continue
        r = v - Q @ (Q.T @ v)
        r = r - Q @ (Q.T @ r)
        if np.linalg.norm(r) / nv < tol:
            dropped.append(names[j])
            continue
        Q = np.column_stack([Q, r / np.linalg.norm(r)])
        kept.append(j)
    return X[:, kept], [names[j] for j in kept], dropped


def _cluster_meat(S, groups):
    """S: n x k matrix of score contributions. Sum within cluster, then outer products."""
    codes, inv = np.unique(groups, return_inverse=True)
    G = len(codes)
    Sg = np.zeros((G, S.shape[1]))
    np.add.at(Sg, inv, S)
    return Sg.T @ Sg, G


def ols(y, X, w, groups, small=True, k_extra=0):
    """Weighted least squares; clustered variance. small=True applies G/(G-1)(N-1)/(N-K) as Stata reg."""
    XtW = X.T * w
    A = XtW @ X
    b = np.linalg.solve(A, XtW @ y)
    e = y - X @ b
    Ainv = np.linalg.inv(A)
    meat, G = _cluster_meat(X * (w * e)[:, None], groups)
    V = Ainv @ meat @ Ainv
    n, k = X.shape
    K = k + k_extra
    if small:
        V = V * (G / (G - 1)) * ((n - 1) / (n - K))
    return b, np.sqrt(np.diag(V)), n, G


def tsls(y, X, Z, w, groups):
    """Two-stage least squares, analytic weights, clustered variance with no finite-sample factor
    (ivreg2 without the option small). X: all regressors (endogenous and exogenous); Z: all instruments."""
    ZtW = Z.T * w
    ZWZ_inv = np.linalg.inv(ZtW @ Z)
    ZWX = ZtW @ X
    Xhat = Z @ (ZWZ_inv @ ZWX)          # first-stage fitted values (exogenous columns reproduce themselves)
    XhW = Xhat.T * w
    A = XhW @ X
    b = np.linalg.solve(A, XhW @ y)
    e = y - X @ b                        # structural residuals, with the actual endogenous values
    Ainv = np.linalg.inv(XhW @ Xhat)
    meat, G = _cluster_meat(Xhat * (w * e)[:, None], groups)
    V = Ainv @ meat @ Ainv
    return b, np.sqrt(np.diag(V)), X.shape[0], G


def demean_by(M, groups):
    """Within transformation: subtract the group mean (weights are constant within a group here)."""
    codes, inv = np.unique(groups, return_inverse=True)
    M = np.atleast_2d(M.T).T if M.ndim == 1 else M
    sums = np.zeros((len(codes), M.shape[1]))
    np.add.at(sums, inv, M)
    cnt = np.bincount(inv).astype(float)
    return M - (sums / cnt[:, None])[inv]
