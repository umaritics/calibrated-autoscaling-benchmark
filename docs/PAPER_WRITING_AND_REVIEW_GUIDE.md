# Paper Writing, Verification & Q1 Reviewer Guide

> **Purpose:** Authoring, data-verification, and pre-submission review standard for *Calibrated Autoscaling Benchmark* (`FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark/main.tex`).  
> **Goal:** Eliminate avoidable numerical/typesetting errors, maintain human empirical systems prose that passes Turnitin AI & similarity checks cleanly, and apply the scientific skepticism of a strict Q1 systems journal reviewer (IEEE TCC / IEEE TSC / ACM SoCC / JSS) *without* tunnel vision.

---

## 1. Empirical Systems Prose DNA & Turnitin / AI-Detection Preservation

An earlier draft (`FA26_Grp36_01.pdf`, Nov 25) triggered **59% AI-detected text** in Turnitin because it relied on templated LLM transitions, abstract noun-heavy topic sentences, and repetitive Related Work summaries. The Dec 2–26 `main.tex` rewrite brought Turnitin down to an acceptable level by adopting a concrete, mechanistic systems voice. **Every future edit must preserve that voice.**

### Do's (Concrete Systems Prose)
- **Lead with mechanisms, timers, hardware, and numbers:**  
  *Good:* `"HPA polls pod CPU or memory usage on a fixed loop and scales out only after utilization crosses a configured threshold."`  
  *Good:* `"That reference leaves 50% idle CPU headroom per pod and overrides Kubernetes' default 300 s cooldown."`
- **Use plain, physical engineering verbs:**  
  Prefer `cuts`, `holds`, `drops`, `polls`, `climbs`, `flattens`, `clears`, `stays pinned`, `undercuts`, `leaves`, `absorbs`, `splits`, `exposes`.
- **Vary sentence rhythm naturally:**  
  Mix crisp 8–14 word declarative sentences (*"Operational and benchmark evidence points the same way."*, *"Offline MAE rankings did not map cleanly onto live control."*) with dense, data-bearing sentences containing bracketed confidence intervals and parenthetical operational context.
- **Synthesize Related Work by mechanism and experimental gap:**  
  Group 2–3 related papers into one comparative clause by *what they actually do* rather than writing one formulaic paragraph per paper:  
  *Good:* `"Hybrid designs pair predictors with queueing, threshold, or model-selection logic: PAHPA combines LightGBM forecasts with a queueing correction to lower p99 latency [26], LARE-HPA adapts scaling thresholds online to trade utilization against latency [5], and Beshley et al. [46] pair Holt–Winters with an LSTM selector..."`
- **Report candid operational friction:**  
  Include exact failure modes and operational realities (*"two third-repeat Tuned runs fell at 89.3% CPU coverage"*, *"froze the host twice on HW"*, *"one early Phase C command-line typo aborted before load began"*). Specific experimental friction is both scientifically honest and unmistakably human.

### Don'ts (AI-Detector Triggers & Hollow Academic Filler)
- **Ban generic LLM filler transitions and inflated Latinate prose:**  
  Never write: `"proliferated in recent years"`, `"Understanding X is prerequisite to..."`, `"underscores"`, `"elucidates"`, `"necessitates"`, `"pivotal"`, `"paramount"`, `"delves into"`, `"leveraging"`, `"holistic"`, `"nuanced"`, `"in the realm of"`, `"it is worth noting that"`, `"notably"`, `"crucially"`, `"demonstrating that X is an intrinsic property"`, or symmetric three-part moralizing endings on every paragraph.
- **Ban templated Related Work openers:**  
  Never start consecutive paragraphs with *"Author et al. [X] propose... Author et al. [Y] introduce... Despite this sensitivity... These works consistently show..."* (this exact pattern was flagged across pages 3–4 of `FA26_Grp36_01.pdf`).
- **Never "thesaurus-spin" technical terms:**  
  Keep exact domain terminology intact (`Horizontal Pod Autoscaler`, `stabilization window`, `ready pod-seconds`, `allocated pod-seconds`, `Holt–Winters`, `95% bootstrap confidence interval`, `Resource Efficiency Index`). Vary sentence structure and physical argument, not standard Kubernetes vocabulary.

---

## 2. Zero-Contradiction Data & Cross-Section Verification Protocol

Every number in the manuscript must follow a single, unbroken chain of custody:

```
Raw logs (requests.csv, metrics.jsonl, summary.json)
  -> Unified analyzer CSVs (r4_all_runs.csv, r4_summary_ci.csv, r4_anova_ftests.json, ...)
    -> 1-to-1 Printed-Table Audit CSVs (results/paper_audit_tables/table_*.csv)
      -> main.tex tables
        -> main.tex prose, figure captions, Abstract, and Conclusion
          -> Compiled main.pdf (and submission PDF copy)
```

### Mandatory Rules
1. **Never hand-calculate or eyeball a summary number in prose.** Every mean, CI, median, IQR, percentage difference, $F$-statistic, $p$-value, and sample size $n$ must come from an analysis script output.
2. **Global Invariant & Propagation Map:** Whenever any experiment batch, policy count, or sample size $n$ changes, cross-check all 9 coupled locations before finishing:
   - **Title & Abstract:** Total accepted runs, batch breakdown, policy count, headline pod-s, error %, $p_{99}$, ANOVA %, and scope qualifier.
   - **Section I (Intro & Contributions):** Batch split arithmetic—verify the parts literally sum to the stated total ($A + B + C + D + E = N_{\text{total}}$).
   - **Fig. 1 (Architecture Diagram & Caption):** Policy counts, run totals per box, gate pass counts.
   - **Section III-A/B/C/E & Table II:** Host hardware provenance (vCPU, RAM, kernel, `kind`, `containerd`), manifest count vs. table row count, exact per-phase run counts, and per-workload $n$.
   - **Section IV Tables:** Exact $n$ per cell, **never bold an SLO-infeasible arm ($E > 1\%$)**, and run internal sanity checks (every mean MUST lie inside `[min, max]`; any $>15$ pp mean-vs-median skew must be explicitly explained or verified against raw logs).
   - **Section IV Prose & Figure Captions:** Purge stale tags (e.g., never leave `"n=1 exploratory"` on a sweep or workload that was expanded to $n=3$ or $n=5$).
   - **Section V (Discussion):** No claim broader than Section IV tables.
   - **Section VI (Threats to Validity):** Remove limitations that new experiments resolved; state honest bounds for new setups (e.g., single-VM multi-node `kind` colocation vs. physical multi-host networking).
   - **Section VII (Conclusion):** Must mirror Abstract and Section IV identically.
3. **Compiled-PDF & Figure Extraction Gate (Never Trust `.tex` Source Alone!):**
   - Always recompile `main.pdf` via `tectonic` (and update any duplicate submission PDF filename) after *every* edit.
   - Include `\input{glyphtounicode}\pdfgentounicode=1` and keep `\tabcolsep` $\ge 3.2\text{pt}$ (using `table*` or concise headers rather than `1.6pt` squishing) so PDF text extractors **never** merge adjacent numeric columns or drop math operators (`+`, `-`, `=`, `\le`, `\sum`).
   - In Matplotlib scripts, always set `pdf.fonttype = 42` and `ps.fonttype = 42`, verify Greek symbols ($\epsilon, \lambda, \Delta$) extract cleanly via `pypdf`, and never leave raw LaTeX `--` in Matplotlib strings (use en-dash `–`).
   - Run `scripts/verify_manuscript_integrity.py` (0 NaNs in audit CSVs, 0 `??` refs, clean `pypdf` number/equation/column extraction) **and** visually inspect rendered pages of `main.pdf` before declaring done.

---

## 3. The Prestigious Q1 Systems Journal Reviewer Mindset (Rigorous Skepticism Without Tunnel Vision)

Before considering any revision ready, step back and interrogate the entire paper through these seven lenses used by senior reviewers at IEEE TCC, IEEE TSC, and ACM SoCC:

1. **Causal Isolation & Counterfactual Discipline:**  
   If we claim *"X reversed Y"* or *"knob A caused effect B"*, did anything else change simultaneously (host vCPUs, measurement window, warmup duration, load generator, rate-limit caps, polling interval)? Either run the matched single-variable control or state the joint attribution explicitly.
2. **Baseline Symmetry & Zero Test-Set Leakage:**  
   Did we give our preferred arm tuning/ablation advantages while leaving baselines handicapped or uncalibrated? Every competitor deserves its strongest fair configuration (e.g., uncapped 70% HPA alongside capped 70% HPA; grid-tuned Holt–Winters alongside default Holt–Winters), and every static pool or floor size must be justified a priori from held-out training/calibration data—never from test-window means.
3. **Metric Pathology & Accounting Completeness:**  
   Audit what every metric hides. Unmasked ratios like `REI = (1-E)/mu_ready` reward 47%-drop overload; `ready_pod_s` understates the cost of slow-starting pods during cold starts by ignoring scheduled-but-unready pods (`allocated_pod_s`); HTTP-200 tail latency ignores dropped/timed-out requests unless paired with scheduled-denominator SLO violation rates. Always report resource reservation (`allocated`) alongside service delivery (`ready`), and gate efficiency strictly by production SLO feasibility ($\epsilon \le 1\%$).
4. **Statistical Power, Dispersion & Multiplicity Control:**  
   Single replicates ($n=1$) cannot separate controller behavior from Kubernetes scheduling jitter. Variance fractions ($\eta^2$) without $F(df_1, df_2)$ and $p$-values cannot separate real host-by-policy interactions from noise. Comparing dozens of arms inflates false positives unless planned contrasts carry Holm–Bonferroni or Benjamini–Hochberg adjustments.
5. **Theory-to-Measurement Reconciliation:**  
   Never leave an analytical curve and an empirical operating point in contradiction without explaining the exact physical mechanism. If a 30 min composite point sits off a single-pulse break-even curve, measure $\Delta P_{\mathrm{pulse}}$, $\Delta r_{\mathrm{quiet}}$, and 300 s stabilization-tail memory from raw telemetry and reconcile the gap quantitatively.
6. **Claim-to-Evidence Boundary (Ambitious Experiments, Honest Scope):**  
   Push the testbed to its physical limits first (multi-pattern $n=5$, I/O-bound microservice, multi-node `kind` cluster, matched duration controls); then draw the claim boundary strictly around what was actually executed live. Never let the Abstract or RQ3 imply live evaluations of offline-only models (GBDT, persistence) or unimplemented external components (`syswe`, Gemini).
7. **Anti-Tunnel-Vision Holistic Coherence Pass:**  
   Fixing one critique locally often introduces a subtle contradiction elsewhere. After all edits are complete, read the compiled PDF end-to-end as a skeptical first-time reader: check that the Abstract, Fig. 1, Methodology, Tables, Discussion, Threats to Validity, and Conclusion tell one unified, contradiction-free story.
