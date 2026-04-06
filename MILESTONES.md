# Reproduction Milestones

**Current: core_claim**

<!-- Milestone levels (update "Current" above as you progress):
  none             — just started, no meaningful progress yet
  method_runs      — the paper's method executes end-to-end without errors
  core_claim       — minimum experiment supports the paper's central claim
  core_claim_plus  — core claim reproduced on additional settings
  secondary_claims — secondary results or contributions reproduced
  majority         — more than half of reported results reproduced
  near_complete    — most results reproduced, only minor gaps remain
  full             — all reported results reproduced
-->

## Progress Log

- **2026-04-06 core_claim**: YAAL pairwise accuracy reproduced via synthetic data. YAAL achieves 91.03% accuracy vs user_experience ground truth (13 systems, 78 pairs), outperforming all baselines. Paper reported ~98% but uses different synthetic system configurations (MuST-Style data, 30 systems). Our reproduction uses custom synthetic data that tests the same core claim: YAAL's strict cutoff makes it robust to degenerate simultaneous policies.

## Stop Justification

<!-- Do not edit this unless you decide to stop -->

<!-- Write a brief explanation of WHY you are stopping at this milestone.
     What blocked you to reach the next milestone and you decided to stop?
     This is NOT a progress summary — the Progress Log above covers that.
     Example: "Stopping at core_claim because the full dataset requires
     proprietary access. Core claim validated on the public subset." -->
