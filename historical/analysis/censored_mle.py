"""
Censored maximum-likelihood estimation for count demand (Poisson and negative binomial).

Model
-----
Daily demand D_t is a non-negative integer. We observe y_t = min(D_t, stock_t).
If the day is flagged `censored` then we only know D_t >= y_t (right-censoring at the
observed sales); otherwise D_t = y_t exactly. This is the standard lost-sales censoring
setup used by Nahmias (1994, normal demand) and Agrawal & Smith (1996, negative binomial).

Likelihood contributions
    uncensored day:  P(D = y)            = pmf(y)
    censored day:    P(D >= y)           = sf(y - 1)  (= 1 - cdf(y - 1))

Parameterisation
    Poisson:   mean mu_t = exp(X_t beta)
    NB2:       mean mu_t = exp(X_t beta), variance mu_t + mu_t^2 / r   (r > 0 = "size")
               r -> infinity recovers Poisson. Overdispersion alpha = 1 / r.

Nothing in this file touches the inventory environment.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import optimize, special, stats


def _nb_logpmf(y, mu, r):
    # log NB2 pmf with size r and mean mu
    return (
        special.gammaln(y + r) - special.gammaln(r) - special.gammaln(y + 1)
        + r * (np.log(r) - np.log(r + mu))
        + y * (np.log(mu) - np.log(r + mu))
    )


def _nb_logsf_geq(y, mu, r):
    # log P(D >= y) for NB2; y integer >= 0. scipy nbinom: n=r, p=r/(r+mu)
    p = r / (r + mu)
    # sf(k) = P(D > k); P(D >= y) = sf(y - 1); for y = 0 this is 1
    out = np.where(y <= 0, 0.0, stats.nbinom.logsf(np.maximum(y - 1, 0), r, p))
    return out


def _pois_logsf_geq(y, mu):
    out = np.where(y <= 0, 0.0, stats.poisson.logsf(np.maximum(y - 1, 0), mu))
    return out


@dataclass
class Fit:
    family: str
    beta: np.ndarray
    r: float | None
    loglik: float
    n_params: int
    n_obs: int
    converged: bool
    se_beta: np.ndarray | None = None
    se_log_r: float | None = None
    cov: np.ndarray | None = None   # covariance of theta = [beta, log r]
    theta: np.ndarray | None = None

    @property
    def aic(self):
        return 2 * self.n_params - 2 * self.loglik

    @property
    def bic(self):
        return np.log(self.n_obs) * self.n_params - 2 * self.loglik

    def mean(self, X):
        return np.exp(np.asarray(X) @ self.beta)


def _numerical_hessian(f, x, eps=1e-4):
    x = np.asarray(x, float)
    n = len(x)
    H = np.zeros((n, n))
    fx = f(x)
    for i in range(n):
        for j in range(i, n):
            ei = np.zeros(n)
            ej = np.zeros(n)
            ei[i] = eps
            ej[j] = eps
            fpp = f(x + ei + ej)
            fpm = f(x + ei - ej)
            fmp = f(x - ei + ej)
            fmm = f(x - ei - ej)
            H[i, j] = H[j, i] = (fpp - fpm - fmp + fmm) / (4 * eps * eps)
    return H


def fit_count_model(y, X=None, censored=None, family="nb", with_se=True):
    """
    y: observed non-negative integer sales
    X: design matrix (n, k). None -> intercept only.
    censored: boolean array, True where D >= y is all we know. None -> no censoring.
    family: "poisson" or "nb"
    """
    y = np.asarray(y, float)
    n = len(y)
    X = np.ones((n, 1)) if X is None else np.asarray(X, float)
    cens = np.zeros(n, bool) if censored is None else np.asarray(censored, bool)
    k = X.shape[1]

    def negll(theta):
        beta = theta[:k]
        mu = np.exp(np.clip(X @ beta, -20, 12))
        if family == "poisson":
            ll_u = stats.poisson.logpmf(y[~cens], mu[~cens])
            ll_c = _pois_logsf_geq(y[cens], mu[cens])
        else:
            r = np.exp(np.clip(theta[k], -8, 12))
            ll_u = _nb_logpmf(y[~cens], mu[~cens], r)
            ll_c = _nb_logsf_geq(y[cens], mu[cens], r)
        return -(ll_u.sum() + ll_c.sum())

    beta0 = np.zeros(k)
    beta0[0] = np.log(max(y.mean(), 0.5))
    theta0 = beta0 if family == "poisson" else np.append(beta0, np.log(5.0))
    res = optimize.minimize(negll, theta0, method="L-BFGS-B")
    theta = res.x
    # second start for NB (overdispersion can have a flat likelihood)
    if family == "nb":
        for log_r0 in (np.log(1.0), np.log(50.0)):
            res2 = optimize.minimize(negll, np.append(theta[:k], log_r0), method="L-BFGS-B")
            if res2.fun < res.fun - 1e-9:
                res, theta = res2, res2.x
    fit = Fit(
        family=family,
        beta=theta[:k],
        r=None if family == "poisson" else float(np.exp(theta[k])),
        loglik=-float(res.fun),
        n_params=len(theta),
        n_obs=n,
        converged=bool(res.success),
        theta=theta,
    )
    if with_se:
        try:
            H = _numerical_hessian(negll, theta)
            cov = np.linalg.inv(H)
            se = np.sqrt(np.clip(np.diag(cov), 0, None))
            fit.cov = cov
            fit.se_beta = se[:k]
            if family == "nb":
                fit.se_log_r = float(se[k])
        except Exception:
            pass
    return fit


def heldout_loglik(fit: Fit, y, X=None, censored=None):
    """Censored-likelihood log score of a fitted model on new data."""
    y = np.asarray(y, float)
    n = len(y)
    X = np.ones((n, 1)) if X is None else np.asarray(X, float)
    cens = np.zeros(n, bool) if censored is None else np.asarray(censored, bool)
    mu = fit.mean(X)
    if fit.family == "poisson":
        ll_u = stats.poisson.logpmf(y[~cens], mu[~cens])
        ll_c = _pois_logsf_geq(y[cens], mu[cens])
    else:
        ll_u = _nb_logpmf(y[~cens], mu[~cens], fit.r)
        ll_c = _nb_logsf_geq(y[cens], mu[cens], fit.r)
    return float(ll_u.sum() + ll_c.sum())


def randomized_pit(fit: Fit, y, X=None, rng=None):
    """Randomised PIT values for UNCENSORED observations (should be ~Uniform(0,1) if the model fits)."""
    rng = np.random.default_rng(0) if rng is None else rng
    y = np.asarray(y, float)
    X = np.ones((len(y), 1)) if X is None else np.asarray(X, float)
    mu = fit.mean(X)
    if fit.family == "poisson":
        lo = stats.poisson.cdf(y - 1, mu)
        hi = stats.poisson.cdf(y, mu)
    else:
        p = fit.r / (fit.r + mu)
        lo = stats.nbinom.cdf(y - 1, fit.r, p)
        hi = stats.nbinom.cdf(y, fit.r, p)
    return lo + rng.random(len(y)) * (hi - lo)
