# Overview

- **Paper ID:** 2509.17349
- **Title:** Better Late Than Never: Meta-Evaluation of Latency Metrics for Simultaneous Speech-to-Text Translation
- **Domain:** Speech Translation / Evaluation Methodology
- **TL;DR:** Evaluates and improves latency metrics for simultaneous speech-to-text translation, proposing YAAL (short-form) and LongYAAL (long-form) together with SOFTSEGMENTER for resegmentation.

## Short Summary

This paper presents the first comprehensive meta-evaluation of latency metrics for simultaneous speech-to-text translation (SimulST). It reveals that existing metrics (AL, LAAL, DAL, ATD, AP) produce inconsistent rankings due to structural bias from artificial segmentation and tail-word handling. The paper proposes YAAL, a refined metric that uses a stricter cutoff to exclude offline tail words, and LongYAAL for unsegmented long-form audio. It also introduces SOFTSEGMENTER, a resegmentation tool using soft word-level alignment, and a diagnostic test to detect degenerate simultaneous policies. YAAL achieves ~98% pairwise accuracy vs true latency, significantly outperforming all existing metrics.

## Key Results

- YAAL achieves 98% pairwise accuracy on short-form systems (vs ~54-73% for existing metrics), and 94% on long-form systems (vs ~71-82% for existing metrics)
- SOFTSEGMENTER outperforms MWERSEGMENTER for resegmentation quality (94% vs 86.4% latency accuracy)
- Up to 72% of words in short-form evaluation are translated offline (after segment boundary), indicating artificial segmentation distorts latency assessment
- Existing metrics (AL, LAAL) perform nearly as well as YAAL once degenerate systems are removed (~99% accuracy)
