---
title: Jump-diffusion models
link-citations: true
---

# Jump-diffusion models

*Reference:* [@Joshi:2003].

### Table of contents

- [Motivation](#motivation)

- [Poisson distribution](#poisson-distribution)

- [Geometric Brownian motion with jumps](#geometric-brownian-motion-with-jumps)

- [Single jump-size case](#single-jump-size-case)

- [Log-normal jump distribution case](#log-normal-jump-distribution-case)

- [Market incompleteness](#market-incompleteness)

- [Sub-replication and previsible functions](#sub-replication-and-previsible-functions)

- [Choosing the measure and model calibration](#choosing-the-measure-and-model-calibration)

- [References](#references)

## Motivation

Jump-diffusion models are an improvement over the regular diffusive model of Black-Scholes, which incorporates sudden stock movements (crashes) in the form of discontinuous jumps. One of the main shortcomings of the Black-Scholes model is absence of smiles - in/out-of-money options have the same implied volatility (by construction), as the process followed by the stock always follows a fixed (perhaps time-dependent) volatility. It provides unique prices as one can replicate (or hedge) an option perfectly.

In jump-diffusion models, the presence of jumps changes this behaviour: one can no longer perfectly hedge across a jump as one would have no prior knowledge of when jumps will occur. There are no unique prices.

Why do jumps produce smiles? This could be understood by viewing option as insurance: there is high demand for slightly out of the money put options as investors want short term protection against market crashes. Banks selling put option are taking on the risk of a crash and the market price reflects the risk tolerance of the banks. This highlights one of the key points of options pricing: in the absence of a unique price, the market chooses the measure which reflects its risk tolerance. We will make the connection to a measure choice more precise.

To model jumps in a continuous setting, we need to choose first a discrete distribution for the jump occurrence. It makes sense to choose one such that the mean number of jumps occurring in time interval of length $t$ is proportional to $t$. Also, it makes sense to require that the probability of a jump is independent from the number of jumps previously occurred (no memory). This leads us to the Poisson distribution.

## Poisson distribution

Suppose we specify the mean rate of occurrence of an event, say $\lambda$. That is, the expectation value of the number of events occurring in time $t$ is $\lambda t$. The Poisson distribution describes the probability that exactly $k$ events will occur in a given time interval.

To obtain the probability distribution, we can make use of the binomial distribution as follows: the probability of $k$ events of probability $p$ occurring out of $n$ trials is

$$
\mathcal{B}(k; p, n) = \frac{n!}{k!(n-k)!} p^k (1-p)^{n-k}.
$$

In our case, we don't have a specified number of trials but a fixed mean of $\lambda t$. So, we can fix $n p = \lambda t$ and take the limit $n\to\infty$:

$$
\lim_{n\to\infty}\mathcal{B}(k; p, n)\bigg|_{p = \lambda t / n} = \frac{n^k}{k!} \left(\frac{\lambda t}{n}\right)^k  \left(1 - \frac{\lambda t}{n}\right)^{n-k} = \frac{(\lambda t)^k}{k!} e^{-\lambda t} \equiv \mathcal{P}(k; \lambda t).
$$

This is the *Poisson distribution.* The probability that no event occurs in interval $[0,T]$ is $e^{-\lambda T}$.

## Geometric Brownian motion with jumps

Let us propose that the stock evolves with geometric Brownian motion with superimposed jumps:

$$
\frac{dS_t}{S_t} = \mu dt + \sigma dW_t + (J-1)dN(t),
$$

where $J$ is a random variable describing the jump-size distribution, and $N(t)$ is the number of Poisson jumps up to time $t$. More precisely, $N(t)$ is a random variable taking on integer values s.t. for all $f$:

$$
\mathbb{E}[f(N(t))] = \sum_{j=0}^{\infty} e^{-\lambda t} \frac{(\lambda t)^j}{j!} f(j).
$$

In a distributional sense, we may write $N(t) \sim \mathcal{P}(\lambda,t)$. By the differential $dN$, we really mean the induced differential $dN(t) = N(dt)$.

**Martingale property:** as before, to obtain a risk-neutral measure we demand $S/B$ be a martingale. There is a small subtlety, however; as we have superimposed discrete jumps on the underlying diffusive process, we should take the expectation with respect to the jump-size and occurrence. That is, we require $\mathbb{E}_{\text{jumps}}[S/B]$ to be driftless.

$$
d\left(\frac{S}{B}\right) = \frac{S}{B}\left( \mu dt + \sigma dW + (J-1) dN(t) - r dt \right).
$$

We know that the Poisson distribution has mean $\lambda dt$, and so $\mathbb{E}[dN(t)] = \lambda dt$. Hence,

$$
\mathbb{E}_{\text{jumps}}[S/B] = \frac{S}{B}\left( \mu + \lambda \mathbb{E}_{J}[J-1] - r \right) dt + \frac{S}{B} \sigma dW.
$$

The risk-neutral process for $S$ therefore has drift:

$$
\mu = r - \lambda \mathbb{E}_J[J-1].
$$

An arbitrage-free price for a European option $O$ with expiry $T$ is obtained by computing

$$
e^{-rT}\mathbb{E}[O(S_T)],
$$

where $S_T$ is evolved with drift $r-\lambda\mathbb{E}_J[J-1]$ and the superposed Poisson jumps.

**Claim (Itô's lemma for Poisson driven processes):** Let $X_t$ be driven with a Poisson process and drift:

$$
dX_t = \mu_t dt + g_t dN_t.
$$

Itô's lemma for such a process reads:

$$
df(X_t) = \mu_t f'(X_t) dt + \left[f(X_{t_-} + g_t) - f(X_{t_-})\right] dN_t.
$$

Of course, any additional stochastic terms (such as Brownian motion) will be orthogonal to the Poisson term (that is, there will be no Itô terms). I will not provide the proof for this here.

Let us compute the process for $\log S_T$. In our case, we let $g_t = S_t(J-1)$ and $f = \log$. The Poisson term becomes:

$$
d(\log S_T) \supset \left( \log(S_T - (J-1)S_T) - \log(S_T) \right) dN_t = \log (J) dN_t.
$$

Hence,

$$
d(\log S_T) = \left( \mu - \frac{1}{2}\sigma^2 \right)dt + \sigma dW + \log (J) dN_t.
$$

Integrating yields

$$
\log S_T = \log S_0 + \left( \mu - \frac{1}{2}\sigma^2 \right)T + \sigma \sqrt{T}\mathcal{N}(0,1) + \sum_{k=0}^{N(T)}\log J_k,
$$

where $N(T)$ is the Poisson-distributed number of jumps in the interval $[0,T]$ and each $J_k$ is a random variable with respect to the jump-size distribution.

This form lends itself well to a Monte-Carlo simulation, which can yield results for any arbitrary jump size distributions. We can obtain analytic results for two particular jump-size distributions: fixed size and log-normal.

## Single jump-size case

With some straightforward algebra one obtains:

$$
\begin{aligned}
\log S_T &= \log S_0 + \left( \mu - \frac{1}{2}\sigma^2 \right)T + \sigma \sqrt{T}\mathcal{N}(0,1) + N(T)\log J \\
&= \log S_0 + \left( r - \frac{1}{2}\sigma^2 \right)T + \sigma \sqrt{T}\mathcal{N}(0,1) + (\mu - r) T + N(T)\log J \\
&= \log\left( S_0 J^{N(T)} e^{(\mu-r)T} \right) + \left( \mu - \frac{1}{2}\sigma^2 \right)T + \sigma \sqrt{T}\mathcal{N}(0,1).
\end{aligned}
$$

Notice that the net effect of the jumps is a shift of the initial spot $S_0$, otherwise everything is identical to the diffusive Black-Scholes case. Let $BS(S_0,\sigma,r,T,K)$ be the Black-Scholes price of an option. The single-jump amplitude jump-diffusion price is then,

$$
\mathbb{E}_{\mathcal{P}}\left[ BS(S_0J^{N(T)} e^{(\mu-r)T},\sigma,r,T,K) \right] = \sum_{k=0}^\infty e^{\lambda T} \frac{(\lambda T)^k}{k!} BS(S_0J^{k} e^{(\mu-r)T},\sigma,r,T,K)
$$

## Log-normal jump distribution case

Suppose $J \sim m \exp(-\frac{1}{2}\nu^2 + \nu Z)$ with $Z \sim \mathcal{N}(0,1)$. Then,

$$
\begin{aligned}
\sum_{k=0}^{N(T)} \log J_k &= \sum_{k=0}^{N(T)} \left(-\frac{1}{2}\nu^2 + \nu Z_k \right) + N(T) \log m \\
&= -\frac{1}{2} N(T) \nu^2 + N(T) \log m + \sum_{k=0}^{N(T)} \nu Z_k.
\end{aligned}
$$

The key point here is that the sum of normally distributed random variables combine into a single normal distributed random variable, and the expression for $\log S_T$ for a fixed $N(T)$ therefore simplifies to:

$$
\log S_T \bigg|_{N(T)}= \log S_0 + \left(\mu - \frac{1}{2}\sigma^2\right) T + \sqrt{\sigma^2 T + N(T)\nu^2} \mathcal{N}(0,1) + N(T) \log m - \frac{1}{2} N(T) \nu^2.
$$

This can be written suggestively as:

$$
\log S_T \bigg|_{N(T)}= \log \left(S_0 m^{N(T)} e^{(\mu-r)T}\right) + \left(r - \frac{1}{2}\left[\sigma^2 + \frac{N(T)\nu^2}{T}\right] \right) T + \sqrt{\sigma^2 + \frac{N(T)\nu^2}{T}}  \sqrt{T} \mathcal{N}(0,1),
$$

which is the Black-Scholes price with shifted spot $S_0 m^{N(T)} e^{(\mu-r)T}$ and volatility $\sqrt{\sigma^2 + N(T)\nu^2/T}$. The price of the option is given by the Poisson expectation of this:

$$
O_T = \sum_{k=0}^\infty \frac{e^{-\lambda T} (\lambda T)^k}{k!} BS(S_k, \sigma_k, r, T, K),
$$

where $S_k = S_0 m^k e^{(\mu-r)T}$ and $\sigma_k = \sqrt{\sigma^2 + k\nu^2/T}$

## Market incompleteness

In the Black-Scholes model, we saw that through Girsanov's theorem one could only change the drift of the stochastic process to obtain an equivalent measure. This is related to the fact that a Brownian motion, in any realization, has second (quadratic) variation $T$ over the interval $[0,T]$ with probability $1$.

Recall that the quadratic variation of a function is:

$$
\lim_{n\to\infty} \sum_{i=0}^{n-1} | f(t_{i+1}) - f(t_i) |,
$$

where $(t_0, t_1,\dots,t_{n})$ is a partition over the interval of interest with the limit such that the supremum of the partition sizes approaches zero.

Returning to stock movements, given any particular realisation of a path one can infer what $\sigma$ is through the second variation of the path, hence recovering a unique arbitrage free price.

With jump-diffusion models, the story is different however. Lucky and unlucky paths occur depending on the number of jumps, and there is no way to read off a unique $\lambda$. Any choice of $\lambda(t)$ will yield a different risk-neutral measure and so we have an uncountably infinite number of prices.

Before we go on to answer how to deal with this, let us recover a lower bound on the price for convex payoff options.

## Sub-replication and previsible functions

Recall the definition for a self-financing portfolio: suppose we have a portfolio of $\alpha$ stocks and $\beta$ riskless bonds. This is said to be a self-financing portfolio if the change in the portfolio's value (in time) equals:

$$
d(\alpha S + \beta B) = \alpha dS + \beta dB.
$$

Note that this doesn't mean that $\alpha$ and $\beta$ are held fixed - that would be very limiting. It means, whatever functions $\alpha$ and $\beta$ are, they are such that

$$
S d\alpha + B d\beta = 0.
$$

Hopefully this is clear from the first equation.

Now that we are dealing with discontinuous jumps, we need to be more careful about determining which functions $\alpha$ and $\beta$ are admissible, as clearly they cannot be functions of time in the usual sense as one should not be able to be perfectly hedged against jumps by construction. Equivalently, we need to express mathematically the condition that the replicating portfolio does not know about when jumps occur.

The underlying problem is due to the fact that if a jump occurs at $t = \tau$, then we have

$$
S_\tau \neq \lim_{t \to \tau_{-}} S_t.
$$

The solution to our problems now becomes clear: the functions $\alpha, \beta$ should not have access to $S_t$ for all $t$, as this provides jump-time information. Instead, we choose *previsible* functions by letting

$$
\alpha = \alpha (t, S_{t_-}), \quad \beta = \beta(t, S_{t_-}).
$$

**Claim:** suppose stock $S$ follows a jump-diffusion process. No arbitrage price of any vanilla option on $S$ with *convex* payoff is *greater than* the price obtained by taking no jumps.

*Proof:* the price of the option is a convex function of spot in the Black-Scholes world. Let $C_{\text{BS}}(t,S_t)$ denote the Black-Scholes price. Continuous hedging strategy is to set up a portfolio worth initially $C_{\text{BS}}(0, S_0)$ and at any given time hold $\partial C_{\text{BS}}/\partial S$ units of stock and rest in bonds. Without jumps, this portfolio replicates the option perfectly.

The key point here is that the value of this delta-hedged portfolio at any given time as a function of $S$ equals the *tangent* line (on the $S$-price plane) through the point $(S_t, C_{\text{BS}}(t,S_t) )$.

Convexity implies that any jump will make the delta-hedged portfolio worth less than the option, since the admissible functions of the self-financing portfolio are previsible. Therefore, the portfolio set up at cost $C_{\text{BS}}(0,S_0)$ is worth less than the payoff at expiry if any jumps occur in the interval $[0,T]$. QED.

## Choosing the measure and model calibration

We saw above that the model is that of an incomplete market, and in fact there were an uncountably infinite number of measures. However, options do have unique (more or less) market prices: the market chooses the measure. One can fit the observed prices to a jump-diffusion model and determine which $\lambda, \sigma$ are implied. A speculator might then assess whether the market is pricing the risk correctly, and trade accordingly.

This is not the end of the story, as the occurrence of a crash or a jump can change the market's opinion on $\lambda, \sigma$ and can therefore change the measure itself. Such markets are said to be *fickle*.

Hence, one cannot hedge perfectly even if one uses stocks, options and bonds, without a perfect model of how the market would react to jumps. The measure keeps changing!

If one prices with a jump-diffusion model, and translates back to Black-Scholes implied volatilities, one can reproduce smiles. One would then like to find a fit $\lambda(t)$ that matches smiles for options of all maturities. This is called *model calibration*.

## References
