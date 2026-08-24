---
title: Black holes and information
link-citations: true
---

# Black holes and information
There is a reason black holes are almost always mentioned alongside quantum gravity. They give an example of a macroscopic system (so macroscopic in fact, that the supermassive black hole in the centre of the Milky Way galaxy has a diameter tens of times larger than our Sun), for which the semiclassical description breaks down. This break down arises in very long time scales, and is a consequence of Hawking radiation.

It was shown by Hawking that leading order quantum effects make black holes emit thermal radiation [@Hawking:1975vcx; @Hawking:1976ra]. The backreaction on the metric causes the event horizon to shrink, and eventually disappear. The process can be roughly understood as the creation of an entangled pair of excitations (Hawking pair) near the horizon. One of the pairs escapes to infinity, constituting the radiation, and the other falls through the horizon. The fundamental issue lies in the fact that since the pairs are pulled out of the vacuum, they contain no information about the black hole interior.

The thermal nature of the radiation creates tension with unitarity if one considers a black hole formed from the collapse of a pure state. The (fine-grained) von Neumann entropy of such a state is identically zero. A naive factorisation of the Hilbert space into the black hole and its radiation would then require $S_{\text{rad}} = S_{\text{black hole}}$ at all times during the evaporation [@Page:1993wv]. The entropy of the radiation monotonically increases with time, yet the fine-grained black hole entropy is bounded above by its coarse-grained Bekenstein-Hawking entropy, $S_{\text{Bek-Haw}}$, which is given by its area measured in Planck units. Hence, there always exists a time at which $S_{\text{rad}} = S_{\text{Bek-Haw}}$, after which the black hole can no longer purify its radiation, leading to the conclusion that time evolution must be non-unitary.

Hawking’s original calculation, as outlined above, is not precise enough [@Raju:2020smc]. Through statistical arguments, it can be shown that in an $e^S$ dimensional Hilbert space, the average deviation in the expectation value of a projection operator between the microcanonical ensemble and a randomly chosen pure state is of order $e^{-S}$. Roughly speaking, to argue that the von Neumann entropy is non-zero one must keep track of corrections of order $e^{-S}$, and for the black hole $S \propto 1/G$ so these corrections are non-perturbative in the gravitational coupling.

Refinements of the information paradox apply the strong sub-additivity inequality to a newly created Hawking pair and the previously emitted radiation to show that, at each step of the radiation the entropy grows by an $\mathcal{O}(1)$ amount that cannot be compensated by small corrections [@Mathur:2009hf]. This line of argument proposes that smooth horizons can’t exist in quantum gravity.
    
A complete resolution of the information problem should be able to identify precisely the mistake in Hawking’s semiclassical calculation and the microscopic physical mechanism that encodes the information in the radiation. Such a resolution will necessarily have to keep track of non-perturbative physics. In the big picture, the hope is that a precise understanding of how the semiclassical description breaks down will further our general understanding of quantum gravity. Black holes provide an explicit example of such a break down.

## References
