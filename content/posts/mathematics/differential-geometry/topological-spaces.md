---
title: Topological spaces
order: 1
---

::: {.definition}
Given a set $X$ and a collection $\mathcal{T} = \{ U_i \mid i \in I \}$ of subsets of $X$, the pair $(X, \mathcal{T})$ is a **topological space** if $\mathcal{T}$ satisfies the following conditions.

1. $\emptyset, X \in \mathcal{T}$.
2. For any (possibly infinite) subset $J \subseteq I$, we have $\bigcup_{j \in J} U_j \in \mathcal{T}$.
3. For any *finite* subset $K \subseteq I$, we have $\bigcap_{k \in K} U_k \in \mathcal{T}$.

The $U_i \in \mathcal{T}$ are called **open sets**, and $\mathcal{T}$ is called a **topology** on $X$. Condition (2) says that the union of any number (possibly infinite) of open sets is an open set. Condition (3) says that the intersection of any finite number of open sets is an open set.
:::

::: {.example title="Discrete topology"}
Define $\mathcal{T}$ as the collection of *all subsets* of $X$. (1) is clearly satisfied. (2) is satisfied because the union of any number of subsets of $X$ is itself a subset of $X$. (3) is satisfied for the same reason, since the intersection of any number of subsets of $X$ is a subset of $X$.

This topology is too general to be useful (at least from a physical perspective).
:::

::: {.example title="Trivial topology"}
Let $\mathcal{T} = \{ \emptyset, X \}$. Since the union of these two sets is $X$ and their intersection is $\emptyset$, this gives a topology on $X$.

This topology is too restrictive to be useful.
:::

::: {.example title="Usual topology"}
There has to be a happy middle between the discrete and trivial topologies, where we include not too many and not too few subsets. To find such topologies, we need to specify $X$ further. The best starting point is $X = \R$.

Let $\mathcal{T}$ be the set of all open intervals $(a,b)$ and their unions. We also allow $a = -\infty$ and $b = \infty$. Let's check that $\mathcal{T}$ is indeed a topology.

1. Taking $a=b$ gives $\emptyset$ (if we want to strictly impose $a < b$ when we define open intervals, we can always include $\emptyset$ in $\mathcal{T}$ by hand). Taking $a = -\infty$ and $b = \infty$ gives $\R \in \mathcal{T}$.
2. A union of unions of open intervals is itself a union of open intervals, so (2) holds by construction.
3. The intersection of two open intervals is either an open interval or the empty set. What if the two open sets are themselves unions of intervals? We simply take all pairwise intersections, one interval from each union, and take their union. The extension to any finite collection follows by induction.

The usual topology on $\R^n$ can be defined by taking all products $(a_1,b_1) \times \cdots \times (a_n,b_n)$ and their unions.
:::

## Why only finite subcollections?

Here is a question. *Why did we restrict condition (3) to finite subcollections?* Let's see what happens if we require arbitrary intersections of open sets to be open.

Consider the usual topology on $\R$. Pick any $a \in \R$ and take the following infinite collection of open intervals centred at $a$.

$$
U_n = \left(a-\frac{1}{n}, a+\frac{1}{n}\right), \quad n = 1, 2, \ldots
$$

No matter how many of these intervals we intersect, as long as we take only finitely many, we get the smallest interval among them. What happens if we take all of them?

::: {.claim}
We have

$$
\bigcap_{n=1}^{\infty} U_n = \{a\}.
$$
:::

::: {.proof}
First, note that $a \in U_n$ for every $n$, and so all we have to show is that there aren't any other elements in this intersection. Given any $x \in \R$ with $|x-a| = \delta > 0$, we choose $n > 1/\delta$. Then $1/n < |x-a|$, so $x \notin U_n$.
:::

The singleton $\{a\}$ is not open in the usual topology, since every open interval containing $a$ also contains other points. If we required arbitrary intersections to be open, we would have to include $\{a\}$ in our topology. Since $a$ was arbitrary, we would have to include every singleton. By condition (2), we would also have to include all of their unions. But every subset of $\R$ is a union of singletons! We would end up with the discrete topology.
