---
title: Grover's search algorithm
date: 2026-12-11
order: 1
short: Grover's search
sub: find one item among N in only √N steps
type: own notes
tags: quantum, crypto
blurb: Searching N items in about √N steps — two reflections in a 2-D plane, drawn with Manim.
---
Grover's algorithm from the ground up, without assuming quantum background.

- a qubit as a unit vector on a circle; the Hadamard transform as a reflection
- the whole algorithm lives in one 2-D plane: oracle and diffusion are two reflections, together a rotation
- inversion about the mean, the "Pythagoras shortcut" and why it takes about (π/4)·√N steps
- success probability vs. number of iterations (and why overshooting hurts)
- what it means for key search: AES-256 stays safe
