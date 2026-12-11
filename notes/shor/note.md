---
title: Shor's algorithm (detailed)
date: 2026-12-11
order: 2
short: Shor's algorithm
sub: how a quantum computer breaks RSA
type: own notes
tags: quantum, crypto
blurb: Factoring as period finding — modular exponentiation, the QFT as clocks and interference, RSA estimates.
---
A detailed walk through Shor's factoring algorithm.

- why factoring reduces to finding the period of `a^x mod N`
- the Fourier basis, roots of unity and the QFT pictured as clocks
- how a comb of states interferes into sharp peaks; the output distribution
- continued fractions, success probability and the classical wrap-up
- resource estimates for breaking RSA-2048, and the three paradigms of quantum speed-up
