---
title: Post-quantum cryptography — lattices, LWE and the 8 essentials
date: 2026-12-11
order: 5
short: Post-quantum crypto
sub: the maths that survives quantum computers: lattices and LWE
type: own notes
tags: crypto, quantum
blurb: Lattices, LWE, ML-KEM, ML-DSA, hash-based and code-based crypto, and real deployment — in linear-algebra language.
---
37 pages covering the eight topics needed for post-quantum cryptography, with a physics lens and a short margin definition for every new term.

- groups, modular arithmetic, Diffie–Hellman and elliptic curves (what Shor breaks)
- security language: KEMs, IND-CPA/CCA, EUF-CMA and the Fujisaki–Okamoto transform
- lattices, good and bad bases, SVP/CVP, LLL/BKZ, and Learning With Errors
- polynomial rings, Ring/Module-LWE and the NTT
- ML-KEM (Kyber) and ML-DSA (Dilithium) end to end, with a toy simulation using real parameters
- hash-based signatures (Lamport, Merkle, SLH-DSA), code-based crypto and the SIKE/Rainbow breaks
- deployment: hybrid TLS, sizes, side channels (KyberSlash) and migration timelines
