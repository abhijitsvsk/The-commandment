# ERTR-03 — ACTIVATION SAFETY AND ABSTENTION

**Scope:** Selective prediction, risk–coverage trade-offs (`SGR` / `SelectiveNet`), confidence estimation, negative evidence modulation, channel agreement, score margins, and deterministic abstention to recover missed required prompts without breaching FPR (`<= 5%` safe headroom, `0%` CapGap).

---

## 1. The Internal Safety Dilemma (`E-0` vs `E-1` vs `E-6`)

- `[VERIFIED FACT]` **Frozen `v4` / `DRR B2-A` Gate (`drr_gate.py`):** Opens strictly via:
  1. High-precision `RULE` (`intent_skills`, e.g., scoped JS/Node memory leak, GSD milestone/wave markers), OR
  2. `META` (`top1_meta >= 9.0`), OR
  3. `CONSENSUS` (`top1_meta == top1_full` AND `top1_meta >= 6.0` AND `top1_full >= 12.0`).
  Blocks `EXTERNAL_PROVIDER_UNSUPPORTED` (`aws`, `azure`, `snowflake`, etc.) first unless GCP migration terms present.
- `[VERIFIED FACT]` **Empirical Trade-Off Observed:**
  - Frozen gate holds `Neg FPR = 1/152 (0.6579%)` and `CapGap = 0/42 (0.0000%)`, yet misses **`5` valid prompts** (`VAL1-057` [`gsheets`], `DEV2-156` [`google-cloud-recipe-onboarding`, `retrieving-developer-knowledge`], `DEV-DIAG-023` [`reverse-engineer-anything`, `troubleshooting`], `DEV2-092` [`gcloud`], `VAL1-052` [`chrome-devtools`]) — where required skills **already existed inside counterfactual `5_raw_top8`**!
  - Conversely, lowering scalar thresholds (`E-6`) or enriching metadata (`E-1`) caused **`14` new negative FPs** (`9.8684%`) AND **`1/42` CapGap collapse (`PH2-075`)** via generic consensus (`top1_meta=8.6554 == top1_full=11.6776` driven by added word `"query"`).
- `[VERIFIED FACT]` **External Gap:** `SkillRouter`, `SKILLRET`, `ToolRet`, `Tool-DE`, and `ToolBench` optimize *positive ranking* with zero calibrated negative abstention. Only `SkillFlow` (`selector/selector.py L148, L243`) fails closed when zero selected skills survive LLM review. Commandment must therefore build a **deterministic statistical abstention gate**.

---

## 2. Selective Prediction Foundations (`EXT-09` & `EXT-10`)

### 2.1 Selection with Guaranteed Risk (`SGR`, Geifman & El-Yaniv, NeurIPS 2017, `arXiv:1705.08500v2`)
- `[VERIFIED FACT]` Given classifier $f$ and bounded confidence estimator $\kappa(x) \in [0, 1]$, a selective gate $(f, g_\theta)$ activates when $\kappa(x) \ge \theta$.
- Given target selective risk bound $r^*$ (e.g., $\text{Neg FPR} \le 0.05$, $\text{CapGap} = 0$) and failure probability $\delta$ (e.g. $0.05$):
  - Evaluate all candidate thresholds $\Theta = \{\kappa(x_i)\}$ ($m = |\Theta|$) on a clean held-out validation set.
  - Let $c_i$ be covered count and $e_i$ be errors (false activations on negative/capgap controls) above $\theta_i$.
  - With Bonferroni correction $\delta' = \delta / m$, the exact finite-sample binomial upper confidence bound $\hat{r}^+(\theta_i) = \text{ClopperPearsonUCB}(e_i, c_i, \delta')$ satisfies:
    $$P\!\left(R(f, g_{\theta^*}) \le r^*\right) \ge 1 - \delta$$
    choosing the **smallest $\theta^*$** (maximum coverage) whose $\hat{r}^+(\theta^*) \le r^*$.
- `[MATHEMATICAL DEDUCTION]` **Why Commandment Needs SGR:** Choosing `E6_tau_9_0_full_12_0` because observed dev FPR `15/152 = 9.87% < 10%` ignores finite-sample uncertainty! Exact Clopper–Pearson upper bound (`clopper_pearson_upper(15, 152, 0.05)`) on `15/152` far exceeds `10%`, explaining why Track A had no safety margin for distribution shift. In contrast, `1/152` gives a low empirical point estimate, while any new gate threshold calibrated on `TRACK_B_DEV_V1` (`N_neg=120, CapGap=50`) **must** certify its upper binomial confidence bound before downstream promotion!

### 2.2 SelectiveNet (`Geifman & El-Yaniv, ICML 2019, arXiv:1901.09192v4`)
- `[VERIFIED FACT]` `SelectiveNet` learns a joint representation optimized for calibrated risk-coverage frontier (**AURC** — Area Under Risk-Coverage Curve) rather than calibrating on unnormalized logits post-hoc.
- `[MATHEMATICAL DEDUCTION]` In stdlib non-neural routing, **AURC minimization** translates directly into designing a **composite bounded selective score $\kappa(q) \in [0, 1]$** that ranks true skill requests strictly above generic-vocabulary negative controls (`E-1` FPs) and capability-gap prompts (`PH2-075`), before choosing the threshold $\theta$ via SGR.

---

## 3. Why Single-Point Thresholds Fail & How Contrastive $\kappa(q)$ Recovers Safe Coverage

Inspecting all `14` `E-1` FPs (`ROUTER_V5_TRACK_A_RESEARCH_CLOSURE.md §5.A`) and `PH2-075` (`§5.E`) reveals **two blind spots** in v4's unnormalized scalar gate:

1. **Zero Runner-Up Separation Margin (`Top-1 - Top-2`):** High scores triggered by common domain words (`python`, `css`, `dark`, `graph`, `script`) lift multiple competing skills similarly (`top1 ≈ top2`), whereas anchored true skill prompts spike sharply on `top1` relative to `top2`.
2. **Zero Negative/Specificity Evidence Modulation:** Matching `"python"` + `"start"` on `automation` contributed just as much BM25 IDF toward opening `META/CONSENSUS` as matching `"gsheets"` or `"chrome-devtools"`!

### 3.1 Proposed Deterministic Selective Gate Score $\kappa(q)$ (`selective_gate_ref.py`)
For non-rule prompts (and strictly downstream of `EXTERNAL_PROVIDER_UNSUPPORTED` early block):

$$\text{spec}(q, d_1) = \frac{\sum_{t \in Q_0 \cap d_1 \cap \mathcal{V}_{\text{spec}}} \text{idf}(t)}{\sum_{t \in Q_0 \cap d_1} \text{idf}(t) + \epsilon}, \qquad \Delta_{\text{rel}} = \min\!\left(1,\; \frac{2(s_{\text{meta},1} - s_{\text{meta},2})}{\max(s_{\text{meta},1}, \epsilon)}\right),$$

$$\kappa_{\text{raw}}(q) = 0.48 \min\!\left(1.25, \frac{s_{\text{meta},1}}{\tau_m}\right) + 0.24 \min\!\left(1.25, \frac{s_{\text{full},1}}{\tau_f}\right) + 0.14\,\Delta_{\text{rel}} + 0.14\,\mathbb{I}[d_{m,1}=d_{f,1}],$$

$$\kappa(q) = \begin{cases}
\min(1, \kappa_{\text{raw}}(q)) & \text{if } \text{spec}(q, d_1) \ge s_{\min}, \\
\min(1, \kappa_{\text{raw}}(q) \cdot \frac{\text{spec}(q, d_1)}{s_{\min}}) & \text{otherwise.}
\end{cases}$$

Where negative-background specificity $\mathcal{V}_{\text{spec}}$ excludes tokens frequent in offline coding/general negative corpora (compute via offline corpus log-odds / document-frequency contrast — **zero test-set peeking**!).

- **Why this Recovers Safe Misses (`[HYPOTHESIS]` to test in `B4`):**
  - Prompts like `VAL1-057` (`gsheets`) or `VAL1-052` (`chrome-devtools`) with moderate `meta` score (`6.5–8.8`) + high `full` score + **sharp winner margin** (`top1 >> top2`) + **high specificity ratio** ($\text{spec} \ge 0.6$) achieve $\kappa(q) \ge \tau_\kappa$ cleanly!
  - Meanwhile `PH2-075` (consensus inflated by generic `"query"`) and `E-1` generic-token FPs (`python`, `path`, `start`, `host`) receive sharp damping from $\text{spec} < s_{\min}$ and small margin $\Delta_{\text{rel}}$ (verified synthetically in `TestSelectiveGate.test_generic_vocabulary_negative_suppression_and_margin`).
- **Counterexample / Failure Mode:** Overly aggressive negative-background pruning could down-weight a true cross-cutting skill whose *entire* query happens to phrase an action generically (`"inspect browser memory heap"` if `"inspect"` and `"browser"` are marked generic). Mitigated by: (a) keeping `RULE` bypass intact for scoped domain intents, and (b) computing specificity ratios on the **matched doc intersection weighted by IDF**, not zeroing generic words outright from retrieval!
