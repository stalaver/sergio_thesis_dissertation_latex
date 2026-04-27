#!/usr/bin/env python3
"""
Apply Group 2 (underexplained content) and Group 3 (redundancy) fixes.
Assumes Group 1 item 1 (340→281) and Group 4 item 10 (wording) already applied.

Usage:
    python apply_group2_3_fixes.py sections.tex -o sections_fixed.tex
"""

import argparse
import sys
from pathlib import Path


def apply_fix(content: str, old: str, new: str, label: str) -> str:
    if old not in content:
        print(f"  ⚠️  NOT FOUND: {label}")
        print(f"    First 80 chars: {old[:80]}...")
        return content
    count = content.count(old)
    if count > 1:
        print(f"  ⚠️  Multiple matches ({count}) for: {label}")
    content = content.replace(old, new, 1)
    print(f"  ✅ {label}")
    return content


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="Input .tex file")
    parser.add_argument("-o", "--output", default=None)
    args = parser.parse_args()

    inpath = Path(args.input)
    outpath = Path(args.output) if args.output else inpath
    content = inpath.read_text(encoding="utf-8")
    print(f"Loaded {inpath} ({len(content)} chars)\n")

    # ==================================================================
    # GROUP 2: Underexplained content
    # ==================================================================
    print("=== GROUP 2: Underexplained Content ===\n")

    # ------------------------------------------------------------------
    # 2. Fix "Avg Failure Steps" → add footnote to table + fix prose
    # ------------------------------------------------------------------
    content = apply_fix(content,
        old=r"""Model & Successes & Failures & Timeouts & Avg Success Steps & Avg Failure Steps \\""",
        new=r"""Model & Successes & Failures & Timeouts & Avg Success Steps & Avg Non-Success Steps\footnotemark \\""",
        label="2a. Rename column: Avg Failure Steps → Avg Non-Success Steps"
    )

    content = apply_fix(content,
        old=r"""\end{tabular}
\end{table}

Qwen's failures involve extended sequences (14.3 avg steps)""",
        new=r"""\end{tabular}
\footnotetext{Averages computed over all non-success traces (natural failures and timeouts combined) in the exclude-errors configuration.}
\end{table}

Qwen's non-success traces involve extended sequences (14.3 avg steps, including timeouts)""",
        label="2b. Add table footnote + fix Qwen prose"
    )

    # ------------------------------------------------------------------
    # 3. Expand data quality journey in Introduction
    # ------------------------------------------------------------------
    content = apply_fix(content,
        old="These failure signatures manifest early in execution, well before the task ultimately fails.\n\nManual trace analysis does not scale.",
        new="These failure signatures manifest early in execution, well before the task ultimately fails. An initial evaluation on easy tasks confirmed that trivially separable outcomes (single-step successes vs.\\ multi-step failures) inflate detection accuracy, motivating a deliberate evaluation design that progressively removes such confounds.\n\nManual trace analysis does not scale.",
        label="3. Add data quality journey sentence to Introduction"
    )

    # ------------------------------------------------------------------
    # 4. Highlight step-count baseline as important control
    # ------------------------------------------------------------------
    content = apply_fix(content,
        old="All methods cluster near the majority baseline (0.667) on F1, confirming this is a genuinely difficult detection problem.",
        new="All methods cluster near the majority baseline (0.667) on F1, confirming this is a genuinely difficult detection problem. The step-count baseline achieves exactly 0.667 (the majority-class F1) across all prefix lengths, demonstrating that no detection signal comes from trace length alone---all methods that exceed 0.667 are detecting behavioral content rather than simply learning that longer traces fail.",
        label="4. Highlight step-count baseline as control in Variant C"
    )

    # ------------------------------------------------------------------
    # 5. Strengthen abstraction level ablation interpretation
    # ------------------------------------------------------------------
    content = apply_fix(content,
        old="This result validates the use of medium-level abstraction (level 1) as the default. The constrained action vocabulary of MiniWoB++ tasks means that additional granularity provides no benefit.",
        new="This result validates the use of medium-level abstraction (level 1) as the default but also highlights a limitation of the evaluation scope: the constrained action vocabulary of MiniWoB++ tasks (33 symbols, single-page forms, BID-only selectors) does not exercise the design space where abstraction levels would differentiate.",
        label="5. Strengthen abstraction ablation interpretation"
    )

    # ------------------------------------------------------------------
    # 6. Foreshadow observation dimension gap in Experimental Setup
    # ------------------------------------------------------------------
    content = apply_fix(content,
        old="All primary experiments use Level~1 (medium) abstraction. The abstraction level ablation (Section~\\ref{sec:results:ablation}) evaluates all three levels.",
        new="All primary experiments use Level~1 (medium) abstraction. The abstraction level ablation (Section~\\ref{sec:results:ablation}) evaluates all three levels. Note that the observation outcome dimension (\\texttt{SUCCESS} vs.\\ \\texttt{FAIL}) is constant across all collected traces due to the trace collection pipeline populating \\texttt{element\\_found} with default values rather than parsing BrowserGym's post-action observation. The implications of this engineering gap are analyzed in Section~\\ref{sec:discussion:library}.",
        label="6. Foreshadow observation gap in Experimental Setup"
    )

    # ==================================================================
    # GROUP 3: Redundancy reduction
    # ==================================================================
    print("\n=== GROUP 3: Redundancy Reduction ===\n")

    # ------------------------------------------------------------------
    # 7. Remove baseline re-listing from Section V-B (Results)
    # Replace the full 8-method enumeration with a back-reference.
    # ------------------------------------------------------------------
    content = apply_fix(content,
        old=r"""Eight methods are compared:

\begin{enumerate}
\item \textbf{BIDE Coverage} (our method): Closed sequential pattern mining via BIDE+ with coverage-based ranking. Produces an interpretable failure pattern library.
\item \textbf{Frequency Vector}: Bag-of-symbols representation with logistic regression.
\item \textbf{N-gram}: Binary n-gram features ($n = 2, 3, 4$) with random forest.
\item \textbf{TaSPM}: Targeted sequential pattern mining --- BIDE+ applied to failure-only traces.
\item \textbf{Process Conformance}: First-order transition model learned from success traces; deviation scoring.
\item \textbf{DeepLog}: LSTM next-symbol prediction trained on success traces; anomaly scoring.
\item \textbf{Bi-LSTM}: Bidirectional LSTM binary classifier with SMOTE oversampling.
\item \textbf{Step Count}: Trivial baseline predicting failure if the trace exceeds a step threshold.
\end{enumerate}""",
        new=r"""The eight methods described in Section~\ref{sec:setup:baselines} are compared: BIDE Coverage (our method), Frequency Vector, N-gram, TaSPM, Process Conformance, DeepLog, Bi-LSTM, and Step Count.""",
        label="7. Remove baseline re-listing from Results section"
    )

    # ------------------------------------------------------------------
    # 8. Slim down symbolization re-description in Section IV-F
    # Replace the full 3-level re-description with a reference + config.
    # ------------------------------------------------------------------
    content = apply_fix(content,
        old=r"""\subsection{Symbolization}
\label{sec:setup:symbolization}

Raw agent traces are converted to symbolic sequences using the TraceSymbolizer module, which encodes each step as a composite symbol. The symbolizer operates at three abstraction levels:

\textbf{Level~0 (Fine)} encodes the action type, selector type, element state, and HTTP status bucket: \texttt{\{ACTION\}\_\{SELECTOR\}\_\{ELEMENT\_STATE\}\_\{HTTP\}}. Example: \texttt{CLICK\_BID\_VISIBLE\_OK}.

\textbf{Level~1 (Medium)} encodes the action type, selector type, and binary outcome (\texttt{SUCCESS} if the element was found and visible, \texttt{FAIL} otherwise): \texttt{\{ACTION\}\_\{SELECTOR\}\_\{SUCCESS|FAIL\}}. Example: \texttt{CLICK\_BID\_SUCCESS}.

\textbf{Level~2 (Coarse)} encodes the action category (\texttt{INTERACTION}, \texttt{INPUT}, \texttt{NAVIGATION}, \texttt{CONTROL}) and binary outcome: \texttt{\{CATEGORY\}\_\{SUCCESS|FAIL\}}. Example: \texttt{INTERACTION\_SUCCESS}.

Reasoning keywords, when present, are appended as suffixes separated by a double underscore. Example: \texttt{CLICK\_BID\_SUCCESS\_\_R\_VERIFY}.""",
        new=r"""\subsection{Symbolization Configuration}
\label{sec:setup:symbolization}

Traces are symbolized using the TraceSymbolizer described in Section~\ref{sec:method:symbolization}. The three abstraction levels (fine, medium, coarse) trade granularity for robustness, with reasoning keywords appended as suffixes when detected.""",
        label="8. Slim symbolization re-description in Experimental Setup"
    )

    # ------------------------------------------------------------------
    # 9. Reduce evaluation configuration re-listing in V-A-3
    # The 5 configs are already defined in IV-I. Replace the full
    # enumeration with a shorter version that references the setup.
    # ------------------------------------------------------------------
    content = apply_fix(content,
        old=r"""We define five evaluation configurations of increasing difficulty, each controlling which outcome categories are included:

\begin{enumerate}
\item \textbf{Full corpus} (1,544 traces): All outcomes included. Serves as a sanity check.
\item \textbf{Exclude errors} (1,226 traces): Remove zero-step crashes. Failure class includes natural failures + timeouts (605 failures, 621 successes).
\item \textbf{Exclude errors, balanced} (${\sim}$1,210 traces): Same as (2) but with the majority class downsampled to match the minority class.
\item \textbf{Variant C} (911 traces): Exclude both errors and timeouts. Only natural failures (290) vs.\ successes (621).
\item \textbf{Variant C, balanced} (${\sim}$580 traces): Same as (4) with balanced classes. The hardest evaluation --- no trivially separable outcomes.
\end{enumerate}""",
        new=r"""We define five evaluation configurations of increasing difficulty (detailed in Section~\ref{sec:setup:eval}), progressively removing trivially separable outcome categories: (1)~full corpus (1,544 traces), (2)~exclude errors (1,226 traces), (3)~exclude errors balanced (${\sim}$1,210), (4)~Variant~C excluding errors and timeouts (911 traces), and (5)~Variant~C balanced (${\sim}$580 traces). The exclude-errors balanced configuration serves as the primary comparison; Variant~C balanced is the hardest evaluation, isolating genuine behavioral failures from multi-step successes.""",
        label="9. Reduce evaluation config re-listing in Results"
    )

    # ==================================================================
    # Write output
    # ==================================================================
    outpath.write_text(content, encoding="utf-8")
    print(f"\nWrote {outpath} ({len(content)} chars)")

    # Count applied
    applied = content  # just for the print
    print("Done.")


if __name__ == "__main__":
    main()