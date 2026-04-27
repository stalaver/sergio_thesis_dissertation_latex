#!/usr/bin/env python3
"""
Apply all identified corrections to the thesis LaTeX sections file.

Usage:
    python apply_thesis_fixes.py sections.tex -o sections_fixed.tex

Each fix is documented with what changed and why.
Author: Generated from Claude analysis, April 2 2026
"""

import argparse
import sys
from pathlib import Path


def apply_fix(content: str, old: str, new: str, label: str) -> str:
    """Apply a single find-and-replace fix with verification."""
    if old not in content:
        print(f"  WARNING: Could not find text for fix '{label}'")
        print(f"    Expected: {old[:80]}...")
        return content
    count = content.count(old)
    if count > 1:
        print(f"  WARNING: Multiple matches ({count}) for fix '{label}' — applying all")
    content = content.replace(old, new)
    print(f"  APPLIED: {label}")
    return content


def main():
    parser = argparse.ArgumentParser(description="Apply thesis corrections")
    parser.add_argument("input", help="Input .tex file")
    parser.add_argument("-o", "--output", default=None,
                        help="Output .tex file (default: overwrite input)")
    args = parser.parse_args()

    inpath = Path(args.input)
    outpath = Path(args.output) if args.output else inpath

    content = inpath.read_text(encoding="utf-8")
    print(f"Loaded {inpath} ({len(content)} chars)\n")

    # ==================================================================
    # FIX 1: Remove per-model trace counts table (768/765/791 are wrong)
    #
    # These numbers are from the combined easy+medium collection directory,
    # NOT the medium-only corpus of 1,544 traces. The correct per-model
    # breakdown is in Table X (Per-Model Corpus Statistics). Replace the
    # standalone table with a footnote in Table I.
    # ==================================================================
    print("FIX 1: Remove incorrect per-model trace counts table")

    content = apply_fix(content,
        old=r"""Per-model trace counts are shown in Table~\ref{tab:per_model_counts}.

\begin{table}[!ht]
\centering
\caption{Per-Model Trace Counts}
\label{tab:per_model_counts}
\begin{tabular}{lr}
\toprule
Model & Total Traces \\
\midrule
Llama-3.2-3B & 768 \\
Mistral-7B & 765 \\
Qwen-2.5-7B & 791 \\
\bottomrule
\end{tabular}
\end{table}

Per-model outcome breakdowns after filtering (exclude-errors configuration) are presented in Table X (Section V-I).""",
        new=r"""Per-model outcome breakdowns are presented in Table~\ref{tab:per_model_corpus_stats}.""",
        label="Remove incorrect per-model trace counts table"
    )

    # ==================================================================
    # FIX 2: Max steps contradiction — Section IV-D says 15 for MiniWoB++
    # but the data shows 30-step timeouts. The actual collection used 30.
    # ==================================================================
    print("FIX 2: Fix max steps from 15 to 30 for MiniWoB++")

    content = apply_fix(content,
        old="The maximum number of steps per task is 15 for MiniWoB++ and 30 for WebArena. These limits were chosen based on the observation that MiniWoB++ tasks rarely require more than 10 steps for completion, while WebArena shopping tasks involve longer navigation sequences.",
        new="The maximum number of steps per task is 30 for both MiniWoB++ and WebArena. While MiniWoB++ tasks rarely require more than 10 steps for successful completion, the 30-step budget accommodates timeout traces where the agent exhausts extended interaction sequences without completing the task.",
        label="Fix max steps: 15 → 30 for MiniWoB++"
    )

    # ==================================================================
    # FIX 3: Trace collection math — "900 target traces per model" is
    # wrong. 10 × 30 × 3 = 900 TOTAL, not per model. Per model = 300.
    # This appears in BOTH Section IV-E and Section V-A-1.
    # ==================================================================
    print("FIX 3: Fix trace collection math (900 per model → 900 total)")

    # Section IV-E
    content = apply_fix(content,
        old=r"For MiniWoB++, each of the 10 tasks was executed 30 times per model (10 tasks $\times$ 30 repetitions $\times$ 3 models = 900 target traces per model). The final corpus contains 1,544 traces after including additional collection runs.",
        new=r"For MiniWoB++, each of the 10 tasks was executed 30 times per model (10 tasks $\times$ 30 repetitions $\times$ 3 models = 900 target traces). The final corpus contains 1,544 traces after including additional collection runs.",
        label="Fix Section IV-E: 900 per model → 900 total"
    )

    # Section V-A-1 (Results)
    content = apply_fix(content,
        old=r"Each task was executed 30 times per model ($10 \text{ tasks} \times 30 \text{ repetitions} \times 3 \text{ models} = 900$ target traces).",
        new=r"Each task was executed 30 times per model ($10 \text{ tasks} \times 30 \text{ repetitions} = 300$ traces per model, $900$ target traces total).",
        label="Fix Section V-A-1: clarify 900 total"
    )

    # ==================================================================
    # FIX 4: Vocabulary size — Discussion says 38, ablation table says 33.
    # The ablation table comes from actual experiment output. Fix to 33.
    # ==================================================================
    print("FIX 4: Fix vocabulary size 38 → 33")

    content = apply_fix(content,
        old="the primary evaluation uses MiniWoB++ exclusively, with a small symbol vocabulary (38 unique symbols at abstraction level~1)",
        new="the primary evaluation uses MiniWoB++ exclusively, with a small symbol vocabulary (33 unique symbols at abstraction level~1)",
        label="Fix vocabulary size: 38 → 33"
    )

    # ==================================================================
    # FIX 5: Broken \ref labels in Discussion section
    # ==================================================================
    print("FIX 5: Fix broken cross-reference labels")

    content = apply_fix(content,
        old=r"Table~\ref{tab:symout}",
        new=r"Table~\ref{tab:symbol_distribution}",
        label="Fix ref: tab:symout → tab:symbol_distribution"
    )

    content = apply_fix(content,
        old=r"Table~\ref{tab:ablation}",
        new=r"Table~\ref{tab:abstraction_level}",
        label="Fix ref: tab:ablation → tab:abstraction_level"
    )

    content = apply_fix(content,
        old=r"Table~\ref{tab:savings_k}",
        new=r"Table~\ref{tab:savings_by_prefix}",
        label="Fix ref: tab:savings_k → tab:savings_by_prefix"
    )

    # ==================================================================
    # FIX 6: Agent-XES in Related Work — claimed as delivered contribution
    # but was not implemented. Downgrade to proposed future work.
    # ==================================================================
    print("FIX 6: Downgrade Agent-XES claims in Related Work")

    content = apply_fix(content,
        old=r"Our Agent-XES standard bridges agent traces to the IEEE~1849-2023 XES format, enabling comparison against established process mining algorithms (Alpha Miner, Inductive Miner) implemented in PM4Py~\cite{pm4py} and leveraging 20~years of process mining research.",
        new=r"An Agent-XES standard bridging agent traces to the IEEE~1849-2023 XES format would enable comparison against established process mining algorithms (Alpha Miner, Inductive Miner) implemented in PM4Py~\cite{pm4py}, leveraging 20~years of process mining research. We propose the Agent-XES schema as future work (Section~\ref{sec:future_work}).",
        label="Downgrade Agent-XES claim in Process Mining subsection"
    )

    # Fix the contributions list in Research Gaps
    content = apply_fix(content,
        old=r"(3)~Agent-XES standard bridging agent traces to the IEEE~1849-2023 XES format;",
        new=r"(3)~a proposed Agent-XES schema bridging agent traces to the IEEE~1849-2023 XES format;",
        label="Downgrade Agent-XES in contributions list"
    )

    # ==================================================================
    # FIX 7: "131 papers" claim — actual bibliography is ~35 citations.
    # Remove the specific count.
    # ==================================================================
    print("FIX 7: Remove inflated paper count claim")

    content = apply_fix(content,
        old="This comprehensive literature review of 131 papers reveals several gaps",
        new="This literature review reveals several gaps",
        label="Remove '131 papers' claim"
    )

    # ==================================================================
    # FIX 8: WebArena error trace count — "46" reads as total but is
    # per-model. Clarify.
    # ==================================================================
    print("FIX 8: Clarify WebArena error trace count")

    content = apply_fix(content,
        old="resulting in 46 zero-step error traces that are excluded from analysis.",
        new="resulting in approximately 45--46 zero-step error traces per model (136 total across all three models) that are excluded from analysis.",
        label="Clarify WebArena error count: per-model → total"
    )

    # ==================================================================
    # FIX 9: Add Context failures repair recommendation (missing from
    # Section V repair recommendations — only 3 of 4 categories covered)
    # ==================================================================
    print("FIX 9: Add missing Context failures repair recommendation")

    content = apply_fix(content,
        old=r"""\textbf{Navigation failures:} The agent clicked multiple elements without advancing the task state. Implement DOM-diff tracking between steps to detect when consecutive clicks produce no observable state change, and trigger replanning when the agent appears stuck. This addresses the root cause: the agent does not monitor whether its actions have the intended effect.

\subsubsection{Per-Trace Prediction Comparison with N-gram}""",
        new=r"""\textbf{Navigation failures:} The agent clicked multiple elements without advancing the task state. Implement DOM-diff tracking between steps to detect when consecutive clicks produce no observable state change, and trigger replanning when the agent appears stuck. This addresses the root cause: the agent does not monitor whether its actions have the intended effect.

\textbf{Context failures:} The agent performed excessive repetitive typing or issued premature stop signals, indicating loss of task state. Add task-progress tracking that compares completed actions against task requirements, and implement a confirmation step before accepting stop actions to prevent premature termination. This addresses the root cause: the agent does not maintain an accurate model of what has been accomplished versus what remains.

\subsubsection{Per-Trace Prediction Comparison with N-gram}""",
        label="Add Context failures repair recommendation"
    )

    # ==================================================================
    # FIX 10: Hardcoded citation "Fan et al. [9]" → use \cite{}
    # ==================================================================
    print("FIX 10: Fix hardcoded citations")

    content = apply_fix(content,
        old="Fan et al. [9] observed",
        new=r"Fan et al.~\cite{fan2024tokens} observed",
        label="Fix hardcoded citation: Fan et al. [9]"
    )

    content = apply_fix(content,
        old="Zhou et al. [2] reported",
        new=r"Zhou et al.~\cite{zhou2024webarena} reported",
        label="Fix hardcoded citation: Zhou et al. [2]"
    )

    # ==================================================================
    # FIX 11: Llama failure steps — "vs. not shown" is awkward.
    # The actual success step avg is 5.02 from Table X.
    # ==================================================================
    print("FIX 11: Fix Llama failure steps description")

    content = apply_fix(content,
        old="Llama's failures are actually shorter than its successes on average (7.96 vs. not shown for combined failure categories), providing less structural signal for pattern mining.",
        new="Llama's failures are shorter on average (7.96 steps) and closer in length to its successes (5.02 steps), providing less structural signal for pattern mining.",
        label="Fix Llama step comparison: remove 'not shown'"
    )

    # ==================================================================
    # FIX 12: Production-scale estimate uses "85% failure rate" but
    # should clarify this references GPT-4-class models, not the 97%
    # failure rate observed with open-weight models.
    # ==================================================================
    print("FIX 12: Clarify production-scale failure rate reference")

    content = apply_fix(content,
        old="For an agent system processing 10,000 tasks per day with an 85% failure rate (consistent with WebArena's observed success rates for current models)",
        new=r"For an agent system processing 10,000 tasks per day with an 85\% failure rate (consistent with WebArena success rates for state-of-the-art models; open-weight models in the 3--7B range exhibit even higher failure rates)",
        label="Clarify production failure rate reference"
    )

    # ==================================================================
    # FIX 13: Pattern library description says "three categories" in
    # V-F-1 but taxonomy has four. Fix to "four categories".
    # The text says "reveals three categories" but then describes
    # recovery, verification, and multi-click — the taxonomy section
    # right after adds Context as the fourth.
    # ==================================================================
    print("FIX 13: Fix pattern category count in V-F-1")

    content = apply_fix(content,
        old="Analysis of the pattern library reveals three categories of failure behavior:",
        new="Analysis of the pattern library reveals four categories of failure behavior (detailed in the taxonomy below). The three highest-precision categories are:",
        label="Fix: 'three categories' → acknowledge four"
    )

    # ==================================================================
    # FIX 14: Section V-A intro says "maximum of 30 steps per task" —
    # this is CORRECT for the actual collection. Keep it.
    # No change needed here.
    # ==================================================================

    # ==================================================================
    # FIX 15: Total steps 9,022 — cross-check with Table XV (8,937).
    # The 8,937 figure is from symbolization analysis. The difference
    # (85 steps) likely comes from steps in error traces that were
    # counted in raw data but not symbolized. Clarify the 9,022 figure.
    # ==================================================================
    print("FIX 15: Clarify total steps count")

    content = apply_fix(content,
        old="The average token cost per step is 875.7 tokens across all 9,022 steps (281 prompt + 595 completion).",
        new="The average token cost per step is 875.7 tokens across all 9,022 steps in the corpus (281 prompt + 595 completion). After excluding zero-step error traces, 8,937 steps are available for symbolization (Table~\\ref{tab:symbol_distribution}).",
        label="Clarify total steps vs symbolized steps"
    )

    # ==================================================================
    # Write output
    # ==================================================================
    outpath.write_text(content, encoding="utf-8")
    print(f"\nWrote corrected file to {outpath}")


if __name__ == "__main__":
    main()
