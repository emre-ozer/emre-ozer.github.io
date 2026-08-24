---
title: Holographic entanglement entropy
link-citations: true
---

# Holographic entanglement entropy

Entanglement entropy plays a central role in holography [@Rangamani:2016dms], and is particularly relevant for the information problem. For static spacetimes in the classical limit, the entanglement entropy is captured holographically through the Ryu-Takayanagi (RT) prescription [@Ryu:2006bv]. It states that the entanglement entropy associated with a CFT subregion $A$ is given by the area of the minimal bulk surface $\tilde{A}$ homologous to $A$, measured in Planck units:

$$
S(A) = \min \frac{1}{4G_{N}} \text{Area}(\tilde{A}).
$$
  
Generalisation to non-static spacetimes is given by the Hubeny-Ryu-Takayanahi (HRT) prescription [@Hubeny:2007xt]. Both prescriptions can be derived via path integral and replica trick methods [@Lewkowycz:2013nqa; @Dong:2016hjy].

Entanglement within the AdS/CFT context is also closely relevant for the "ER=EPR" proposal [@Maldacena:2013xja], which roughly states that quantum entanglement on the boundary theory builds up, or connects, the bulk geometry. The motivating example for this is the thermofield double state:

$$
|\text{TFD}\rangle \sim \sum_{i} e^{-\beta E_{i} / 2} |E_{i}\rangle \otimes |E_{i}\rangle,
$$

which is a particular purification of a Gibbs state and is dual to the maximally extended AdS-Schwarzschild spacetime. Even though any individual state in the sum corresponds to a disconnected geometry, an entangled superposition yields a connected spacetime.

A related construction considers a one-parameter family of CFT states $|\Psi_{\lambda}\rangle$, with each member corresponding to a semiclassical dual geometry. The family is such that the entanglement entropy between a region and its compliment monotonically decreases with $\lambda$. Geometrically, through the RT formula we deduce the dual spacetimes are such that the area of the dividing surface decreases monotonically, and so the spacetime eventually "pinches off" and becomes disconnected once there is no more entanglement.

## Quantum extremal surfaces

Leading order quantum corrections to the HRT formula gives the quantum extremal surface (QES) prescription [@Engelhardt:2014gca]:

$$
S(A) = \min \; \text{ext}\bigg[ \frac{\text{Area}(\tilde{A})}{4G_{N}} + S_{\text{bulk}}(\tilde{A}) \bigg]
$$

where $S_{\text{bulk}}(\tilde{A})$ is the von Neumann entropy of the bulk quantum fields to one side of $\tilde{A}$. The prescription instructs to extremise the geometric area term together with the entropy of bulk fields.

The QES prescription has been used to successfully recover the Page curve from an evaporating AdS black hole [@Almheiri:2019psf; @Penington:2019npb]. The setups either directly or indirectly use JT gravity coupled to a reservoir as either the gravity theory on $\text{AdS} _{2}$ [@Almheiri:2019psf] or through dimensional reduction of the near horizon region of a higher dimensional asymptotically flat black hole [@Penington:2019npb]. In both setups, the entropy of the radiation is computed through the so called "island formula":

$$
S_{\text{rad}} = \min \; \text{ext} \bigg[ \frac{\text{Area}(\partial I)}{4 G_{N}} + S_{\text{bulk}}(\Sigma_{\text{rad}} \cup \Sigma_{I}) \bigg],
$$

where, the island $I$ is a spacelike bulk surface disconnected from the boundary. $\Sigma_{I}$ is any Cauchy slice in the causal wedge of $I$, and $\Sigma_{\text{rad}}$ is a Cauchy slice of the reservoir.

At early times, it is found that $I = \emptyset$ is the minimal QES and so the entropy of the radiation is simply $S_{\text{bulk}}(\Sigma_{\text{rad}})$, agreeing with the usual semiclassical calculation. At late times, however, a phase transition between the minimal QESs takes place and a surface residing just inside the black hole horizon becomes minimal, saturating the entropy at roughly $\sim S_{\text{Bek-Haw}}$ which decreases monotonically as the black hole evaporates. Hence, the Page curve is recovered.

The phase transition in the minimal QES is caused by the growing entanglement between the radiation and the black hole interior, as more Hawking pairs are created. At sufficiently late times, the gradient of $S_{\text{bulk}}(\Sigma_{\text{rad}} \cup \Sigma_{I})$ is able to compete with the gradient of the area term, shifting the location of the QES. The island in the late time phase includes almost all of the black hole interior, but never extends beyond the horizon.

The key difference of the island formula from the usual QES prescription is the inclusion of disconnected slices. This can be justified through a sum over topologies in the Euclidean gravitational path integral [@Almheiri:2019qdq; @Penington:2019kki; @Marolf:2020rpm]. Topologies that geometrically connect replica copies are referred to as "replica wormholes". The phase transition in the minimal QES can be understood as a phase transition in the dominant saddle point geometry.

As a final comment, the expectation that the entropy follows a Page curve relies on the assumption that the black hole and its radiation, as subsystems, factorise in the Hilbert space of the quantum gravitational theory. There are claims that this factorisation fails, and that in gravity all information is stored holographically at the boundary and hence the fine-grained entropy is expected not to follow a Page curve [@Raju:2021lwh]. Further investigations of the Hilbert space factorisation issue would likely need to make use of the algebraic QFT framework, applied to theories with diffeomorphism invariance [@Faulkner:2022mlp].

## References
