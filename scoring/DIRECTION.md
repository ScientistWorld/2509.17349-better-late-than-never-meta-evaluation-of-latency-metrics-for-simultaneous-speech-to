# Research Direction

## Research Problem

This paper improves latency evaluation for simultaneous speech-to-text translation (SimulST). The core question is whether automatic latency metrics can reliably approximate user-perceived delay, enabling fair comparison between SimulST systems without expensive human evaluation.

## Core Contribution

The paper's key contribution is YAAL (Yet Another Average Lagging), a latency metric that uses a stricter cutoff (τ_YAAL = max{i | d_i < |X|}) to exclude tail words (emitted after segment end). This makes YAAL robust to degenerate simultaneous policies where systems emit cheap prefixes but finish most translation offline. The scientist must work on improving latency metric design for SimulST.

## Approach Scope

The scientist should focus on the latency metric computation itself. They may:
- Implement new latency metrics or refine YAAL/LAAL/AL/DAL/AP/ATD
- Design better ground truth approximations for user experience
- Improve the pairwise accuracy metric evaluation framework
- Create better synthetic system data that tests metric robustness
- The scientist may NOT modify the synthetic dataset generation in ways that make the evaluation easier (e.g., making systems more distinct)

## Out of Bounds

- Training ML models to predict latency (the paper is about metrics, not models)
- Using external datasets instead of the provided synthetic data
- Modifying the evaluation protocol to make metrics look better
- Implementing fundamentally different approaches (e.g., neural network-based latency prediction)
