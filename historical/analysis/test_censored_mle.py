"""Recovery test on a CLEARLY SYNTHETIC fixture (not a finding about any real data)."""
import sys, numpy as np
sys.path.insert(0, "analysis")
from censored_mle import fit_count_model
rng = np.random.default_rng(1)
n = 3000
mu, r = 20.0, 8.0
D = rng.negative_binomial(r, r/(r+mu), n)
cap = rng.integers(10, 40, n)
y = np.minimum(D, cap); cens = D >= cap
naive = fit_count_model(y, family="nb", with_se=False)
cm = fit_count_model(y, censored=cens, family="nb")
print("true mean 20, size 8; censored share %.2f" % cens.mean())
print("naive  (ignores censoring): mean %.2f size %.2f" % (naive.mean(np.ones((1,1)))[0], naive.r))
print("censMLE                   : mean %.2f size %.2f (se log r %.2f)" % (cm.mean(np.ones((1,1)))[0], cm.r, cm.se_log_r))
assert abs(cm.mean(np.ones((1,1)))[0]-20) < 1.0
