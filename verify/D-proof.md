Exact proof and certificate for every (n,k), 2<=n<=5 and 2<=k<=7.

Write s=sum(A), a=min(A), b=max(outside), q=sum(outside), and delta=q/n-(n-1)s/n+a-b. EF1 bounds each outside bundle sum by s+b. Each is also at most kb. If a=0, delta <= -b/n <=0, a certificate obtained by summing the n-1 EF1 inequalities. If b=0, EF1 makes PROPf1 automatic. Otherwise a>0 and the global zero belongs to an outside bundle; that bundle has sum <=(k-1)b. Also ka<=s.

Consequently, with t=s/b,
 delta <= b*F(t),
 F(t)=((n-2)min(t+1,k)+min(t+1,k-1)-(n-1)t)/n+t/k-1.
This uses only nonnegative multiples 1/n of EF1/bundle-cap inequalities and 1/k of ka<=s. On [0,k-2], [k-2,k-1], and [k-1,infinity), slopes are respectively 1/k, 1/k-1/n, and 1/k-(n-1)/n. The last slope is nonpositive for all specified n,k. Thus the maximum occurs at 0,k-2,k-1 (also checking k is harmless). Values at the two substantive breakpoints are 1-2/k-1/n and 1-2/n-1/k; F(0)=-1/n (for k=2 the coincident breakpoint has that value). Therefore
 max positive shortfall = max(0,1-2/k-1/n,1-2/n-1/k).
Since 0<b<=1, a positive maximum uses b=1. At either maximizing breakpoint t in {k-2,k-1}, take every owned item=t/k, n-2 outside bundles with sum min(t+1,k), and one outside bundle consisting of a zero and k-1 entries with sum min(t+1,k-1). Fill these sums with ones then a possible fraction and zeros. Every EF1 inequality holds, all entries lie in [0,1], and the upper bound is attained. All positive cases in D.json satisfy s<T and are verified by direct rational arithmetic. Where the displayed bound is nonpositive, the preceding weighted inequalities and slope analysis are an exact proof of EF1=>PROPf1 (including unnormalized values by scaling).
