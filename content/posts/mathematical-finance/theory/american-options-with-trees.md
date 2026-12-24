---
title: American options with trees
---

# American options with trees

[Binomial tree: C++ implementation](/posts/mathematical-finance/computational-methods/binomial-tree-cpp-implementation)

This is a quick study of how early exercise features affect vanilla option prices. We focus on European and American call and put options, and consider their prices as functions of the dividend rate, spot and expiry.

### Table of contents

- [Theory: qualitative features](#theory-qualitative-features)

- [Observations](#observations)

## Theory: qualitative features

Here are some theoretical results:

1.  An American option is worth at least as much as a European option with the same parameters, as it carries all the rights of a European option:

    $$
    \text{American option price} \geq \text{European option price}.
    $$

2.  For non-dividend paying underlyings, the American and European call option prices are exactly equal. To see this, consider the following no-arbitrage argument. Let $S_t$ be a non-dividend paying stock, $Z_t$ a zero-coupon bond maturing at time $T$ and $C_t$ a vanilla call option struck at $K$ with maturity $T$. Consider a portfolio of one call option and $K$ units of zero-coupon bonds. At $t=T$, the value of the portfolio is:

    $$
    C_T + K Z_T = (S_T - K)_{+} + K \geq S_T.
    $$

    Hence, by the no-arbitrage monotonicity theorem we must have for any $t \in [0,T]$, that

    $$
    C_t + K Z_t \geq S_t \quad \Leftrightarrow \quad C_t \geq S_t - K Z_t.
    $$

    For positive interest rates, we have $Z_t < 1$ and so for $t \in [0, T)$:

    $$
    C_t > S_t - K.
    $$

    That is, a call option on a non-dividend paying underlying is always worth more than its intrinsic value. Therefore, it is never optimal to exercise such an option early.

3.  What happens when dividends are introduced? We can answer this qualitatively as follows: consider a call option on a dividend paying stock. The dividend payments may make it more profitable to exercise early, as the earlier the option is exercised, the more the dividend payments. And so, we would expect the price difference between European and American call options to increase as the dividend rate is increased (with everything else held constant).

    On the other hand, the opposite argument would suggest the put price differences between European and American options should be decreasing as a function of dividend rate. Early exercise becomes less preferable as we would be foregoing on more dividend payments by selling the stock earlier.

    As a final comment, I should mention that it is not the dividend rate itself that matters, but its value with respect to the interest rate. This should make intuitive sense, as the dividend rate governs the riskless profit provided by the equity, and the interest rate governs the riskless profit provided by the money market account.

## Observations

For all of the following, I fix the number of time steps to $N=500$, and always compute the even-odd averaged tree price. For European options, I use the analytic prices.

### Part 1: dividend rate

We consider first the at-the-money case.

![*Figure 1: At-the-money $(S=K=100)$ American and European call (left) and put (right) option prices as a function of the ratio of dividend and interest rates $d/r$. The remaining parameters are fixed to $r=0.05, T=1, \sigma =0.2.$*](/images/american-options-with-trees-dividends-atm.svg){width=1000}

As expected, at $d=0$ the European and American call prices match, with their difference increasing as a function of $d/r$. The opposite trend is observed for the put option, with the greatest price discrepancy at $d=0$.

Let us now consider the case $K < S$.

![*Figure 2: In/out-the-money $(S=100, \; K=80)$ American and European call (left) and put (right) option prices as a function of the ratio of dividend and interest rates $d/r$. The remaining parameters are fixed to $r=0.05, T=1, \sigma =0.2.$*](/images/american-options-with-trees-dividends-low-strike.svg){width=1000}

The put option prices converge, although a slight difference can still be observed at $d=0$. The call option price displays a qualitatively different trend: after some dividend rate (around $d \approx 0.75 r$), it becomes more profitable to immediately exercise the option (as it is worth 20 at $t=0$), and so the price saturates at the initial intrinsic value.

Finally, consider the $S < K$ case.

![*Figure 3: Out/in-the-money $(S=100, \; K=120)$ American and European call (left) and put (right) option prices as a function of the ratio of dividend and interest rates $d/r$. The remaining parameters are fixed to $r=0.05, T=1, \sigma =0.2.$*](/images/american-options-with-trees-dividends-high-strike.svg){width=1000}

The opposite trend to the case before is observed: call prices converge and the put price saturates at $K-S = 20$ below some dividend rate $d \approx 1.25r$.

### Part 2: time to expiry

Now, consider the call and put prices as a function of time to expiry $T$. We expect the American options to be monotonically increasing in $T$ since more time simply gives the holder more early exercise opportunities. The same cannot be said about European type options. Finally, we expect the American and European prices to converge as $T\to 0$ as the early exercise opportunities disappear. This is indeed what is observed for at-the-money options.

![*Figure 4: At-the-money $(S=100, \; K=100)$ American and European call (left) and put (right) option prices as a function of the time to expiry. For the put option, the dividend rate is $d=0$, whereas for the call it is $d=0.05$. The remaining parameters are fixed to $r=0.05, \sigma =0.2.$*](/images/american-options-with-trees-expiry.svg){width=1000}

### Part 3: spot

In this part, we plot American and European call and put option prices as a function of the spot. We also plot the payoff (intrinsic value). We expect to see the American option prices to be greater than the payoff at all values of spot, as if the payoff were to exceed the price there would be an arbitrage opportunity through immediate exercise. The European options are not subject to such bounds.

![*Figure 5: American and European call (left) and put (right) option prices as a function of the spot. For the put option, the dividend rate is $d=0$, whereas for the call it is $d=0.1$. The remaining parameters are fixed to $r=0.05, T=1, \sigma =0.2.$*](/images/american-options-with-trees-spot.svg){width=1000}
