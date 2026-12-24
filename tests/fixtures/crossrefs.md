---
title: Cross-references
toc: true
number-sections: true
---

See section @sec:next and theorem @thm:b. Cite [@example].

## First

Equations [@eq:a; @eq:b] and @eq:a--@eq:c.

:::: {.theorem #thm:a title="First result"}
From definition @def:a and figure @fig:b,

$$x$$ {#eq:a}

::: {.definition #def:a}
A set $X$.
:::
::::

::: {.proof}
By @eq:b.
:::

![Sketch](/plot.svg){.unnumbered}

![First](/plot.svg){#fig:a width=600}

### Details

$$y$$ {#eq:b}

![See figure @fig:a.](/plot.svg){#fig:b}

::: {.theorem .unnumbered}
Unnumbered.
:::

::: {.theorem #thm:b}
Second.
:::

## Second {#sec:next}

$$z$$ {#eq:c}

::: {.theorem #thm:c}
Third.
:::

![Last](/plot.svg)
