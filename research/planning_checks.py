"""Illustrative fixed-SRS count limits and workload arithmetic for WMG.
Not a complete survey inference pipeline. No empirical labels are used.
"""
from scipy.stats import hypergeom
from math import ceil

def fixed_srs_count_limits(N, n, x, alpha=0.05):
    """One-sided (1-alpha) lower and upper count limits, separately.
    Use alpha/2 in both tails for a conservative two-sided (1-alpha) interval.
    For unresolved cases call with x=known positives for lower and
    x=known positives+unresolved for upper. Do not pool adaptive audits.
    """
    if not (isinstance(N,int) and isinstance(n,int) and isinstance(x,int) and 0 < n <= N and 0 <= x <= n and 0 < alpha < 1):
        raise ValueError('Invalid finite population, sample, count or alpha')
    lo, hi = x, N-n+x
    a,b=lo,hi
    while a<b:
        m=(a+b)//2
        if hypergeom.sf(x-1,N,m,n)>=alpha: b=m
        else: a=m+1
    lower=a
    a,b=lo,hi
    while a<b:
        m=(a+b+1)//2
        if hypergeom.cdf(x,N,m,n)>=alpha: a=m
        else: b=m-1
    return lower,a

def omission_only_bounds(R,A,U):
    if not (R>0 and 0<=A<=R and U>=0): raise ValueError('Invalid totals')
    return A/(R+U),(A+U)/(R+U)

def workload_hours(categories, extra_hours=0):
    """Counts must be mutually exclusive; verify actual pair IDs upstream."""
    if extra_hours<0 or any(n<0 or t<0 for n,t in categories): raise ValueError('Invalid workload')
    return sum(n*t for n,t in categories)/60 + extra_hours

if __name__=='__main__':
    assert fixed_srs_count_limits(30,30,0)==(0,0)
    assert fixed_srs_count_limits(30,30,9)==(9,9)
    for N,n in [(40,10),(80,30),(8000,30)]:
        for x in range(n+1):
            l,u=fixed_srs_count_limits(N,n,x)
            assert x<=l<=u<=N-n+x
            assert hypergeom.sf(x-1,N,l,n)>=.05
            assert hypergeom.cdf(x,N,u,n)>=.05
            if l>x: assert hypergeom.sf(x-1,N,l-1,n)<.05
            if u<N-n+x: assert hypergeom.cdf(x,N,u+1,n)<.05
    assert fixed_srs_count_limits(8000,30,3)[1]>=fixed_srs_count_limits(8000,30,0)[1]
    assert omission_only_bounds(2000,400,0)==(.2,.2)
    assert abs(workload_hours([(48,16),(90,16),(47,24),(415,8)])-110.9333333333)<1e-8
    assert abs(workload_hours([(48,16),(180,16),(68,24),(604,8)])-168.5333333333)<1e-8
    print('PASS: finite-SRS limit boundary, census, unresolved monotonicity, omission and workload tests; zero-positive 8000/30 upper count:', fixed_srs_count_limits(8000,30,0)[1])
