import math

def binom_cdf(k, n, p):
    if k < 0: return 0.0
    if k >= n: return 1.0
    total = 0.0
    for j in range(k + 1):
        total += math.comb(n, j) * (p ** j) * ((1.0 - p) ** (n - j))
    return total

def clopper_pearson_upper(k, n, alpha=0.05):
    if k == 0:
        return 1.0 - (alpha ** (1.0 / n))
    if k == n:
        return 1.0
    # Solve binom_cdf(k, n, p) = alpha
    low = 0.0
    high = 1.0
    for _ in range(60):
        mid = (low + high) / 2.0
        val = binom_cdf(k, n, mid)
        if val > alpha:
            low = mid
        else:
            high = mid
    return mid

print("k=0, n=30:", clopper_pearson_upper(0, 30))
print("k=1, n=30:", clopper_pearson_upper(1, 30))
