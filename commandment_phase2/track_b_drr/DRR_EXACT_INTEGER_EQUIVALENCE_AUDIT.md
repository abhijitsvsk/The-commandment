# THE COMMANDMENT — TRACK B DRR EXACT-INTEGER EQUIVALENCE & LATENCY OUTLIER AUDIT

**Scope:** Read-only mathematical and performance audit of [drr_fusion.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/drr_fusion.py) (`2d0a5148...`) and [drr_router.py](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/drr_router.py) (`b04998f2...`) against the supplied mathematical oracle `reference.py` (`cc896cf5...`) and `SPEC.md` (`ff7b9f6e...`).  
**Audit Verdict:** `[VERIFIED]` Exact order-isomorphism and exact rational score equality proved and verified across `8` edge-case families and `500/500` differential fuzz trials. Maximum smoke latency outlier (`1125.0271 ms` in `B2-B`) retained without clipping; root cause of single-call spike remains empirically unattributed beyond directly measured data.

---

## 1. Exact Mathematical Equivalence Derivation

### 1.1 Definitions

For any query and valid channel inputs `(res_m, res_f, res_n)` over canonical skill universe $V$ ($|V| = 95$):

1. Each channel score $v \ge 0$ (4-decimal fixed precision) is mapped via exact base-10 scaling `to_exact_units(v)` to an integer $u = 10^4 v \in \mathbb{Z}_{\ge 0}$, rejecting negative, non-finite, boolean, and sub-$10^{-4}$ fractional inputs.
2. Scanning channel $c \in \{0, 1, 2\}$ in order $i = 1, 2, \dots, n_c$, retain only positive integers $u > 0$, storing the **last positive occurrence** per skill ID $s \in V$:
   $$u_c(s) \in \mathbb{Z}_{>0} \text{ if present positively, else } 0; \qquad r_0(s) = \text{last positive } 1\text{-based index in channel } 0.$$
3. Let channel weights be rational constants:
   $$w_0 = 1 = \frac{5}{5}, \qquad w_1 = \frac{4}{5}, \qquad w_2 = \frac{6}{5}.$$
4. Let the pre-suppression channel maxima over retained positive entries be:
   $$m_c = \max_{s \in V} u_c(s) \in \mathbb{Z}_{\ge 0}, \qquad c \in \{0, 1, 2\}.$$
   If no positive entry exists in channel $c$, then $m_c = 0$ and channel $c$ contributes $0$.

### 1.2 Theorem (Exact Integer Order-Isomorphism & Score Identity)

Define non-zero positive scaling multipliers $m_c' = m_c$ if $m_c > 0$, else $1$. Define the strictly positive query-constant denominator and integer channel weights:

$$D = 15 \, m_0' \, m_1' \, m_2' \in \mathbb{Z}_{>0},$$

$$p_0 = \mathbb{1}_{m_0 > 0} \cdot 5 m_1' m_2', \qquad p_1 = \mathbb{1}_{m_1 > 0} \cdot 4 m_0' m_2', \qquad p_2 = \mathbb{1}_{m_2 > 0} \cdot 6 m_0' m_1'.$$

Define $N_{\mathrm{int}}(s) = p_0 u_0(s) + p_1 u_1(s) + p_2 u_2(s) \in \mathbb{Z}_{\ge 0}$. Then for every skill $s \in \text{rules} \cup \bigcup_{c=0}^2 \{s : u_c(s) > 0\}$:

$$\frac{N_{\mathrm{int}}(s)}{D} = S(s) := \frac{1}{3} \sum_{\substack{c \in \{0,1,2\} \\ m_c > 0}} w_c \frac{u_c(s)}{m_c}.$$

**Proof:**  
Check each channel term in $\frac{N_{\mathrm{int}}(s)}{D}$:
- For $c = 0$: if $m_0 = 0$, $p_0 = 0$ (term is $0$); if $m_0 > 0$, then $m_0' = m_0$ and
  $$\frac{p_0 u_0(s)}{D} = \frac{5 m_1' m_2' u_0(s)}{15 m_0 m_1' m_2'} = \frac{1}{3} \cdot 1 \cdot \frac{u_0(s)}{m_0}.$$
- For $c = 1$: if $m_1 = 0$, $p_1 = 0$; if $m_1 > 0$, then $m_1' = m_1$ and
  $$\frac{p_1 u_1(s)}{D} = \frac{4 m_0' m_2' u_1(s)}{15 m_0' m_1 m_2'} = \frac{1}{3} \cdot \frac{4}{5} \cdot \frac{u_1(s)}{m_1}.$$
- For $c = 2$: if $m_2 = 0$, $p_2 = 0$; if $m_2 > 0$, then $m_2' = m_2$ and
  $$\frac{p_2 u_2(s)}{D} = \frac{6 m_0' m_1' u_2(s)}{15 m_0' m_1' m_2} = \frac{1}{3} \cdot \frac{6}{5} \cdot \frac{u_2(s)}{m_2}.$$

Summing all three channels yields $N_{\mathrm{int}}(s) / D = S(s)$ identically in $\mathbb{Q}$. Since $D > 0$ depends only on the query's pre-suppression channel maxima and is independent of $s$:

$$\forall a, b:\quad S(a) > S(b) \iff N_{\mathrm{int}}(a) > N_{\mathrm{int}}(b), \qquad S(a) = S(b) \iff N_{\mathrm{int}}(a) = N_{\mathrm{int}}(b).$$

Because Python `int` has arbitrary precision (unbounded word size, no float rounding or integer overflow), sorting by `(s not in rules_set, -N_int(s), ranks_m.get(s, 999999), s)` induces the **exact total order** of `reference.score_fusion`'s key `(s not in rules, -scores[s], ranks[0].get(s, 999999), s)`. $\blacksquare$

---

## 2. Explicit Edge-Case Verification (`[VERIFIED]`)

Executed via standalone differential audit (`audit_exact_int_equivalence.py`, exit code `0`) against `reference.py`:

| Edge Case | Verification Coverage | Result |
|---|---|---|
| **Zero-score channels** | All `8` active/empty bitmasks (`0..7`) over `(m, f, n)`, including explicit `0.0` rows | `PASS` (all 8 bitmasks identical order & exact `Fraction` strings) |
| **Duplicate canonical IDs** | Multi-occurrence rows (`20.0`, `10.0`, `2.0`, trailing `0.0`) on duplicate IDs (`profiles_97` also has `contextguard`, `retrieving-developer-knowledge`) | `PASS` (`2.0` overwrote `20.0`; trailing `0.0` ignored; `max` became `10.0`, score `1/15`) |
| **Pre-suppression normalization maxima** | `gcloud: 40.0` suppressed via `suppress_gcp=True` leaving `a11y-debugging: 10.0` | `PASS` (`maxima_units=[400000,0,0]`, score stays `1/12` — never rescaled to `1/3`) |
| **Rule priority** | Low-scoring rule skills (`2.5`) vs high-scoring non-rule skill (`50.0`), plus rule-only skills at $S=0$ | `PASS` (`rules_set` strictly precedes non-rules; within-rule sorted by `-S`) |
| **Exact ties & deterministic tie-breaking** | Cross-channel rational ties (`1/3*(3/4)` vs `1/3*(1/4 + (4/5)*(5/8)) = 1/4`) resolved by `ranks_m` then `skill_id` ascending | `PASS` |
| **Invalid numeric inputs** | `-0.0001`, `-1`, `NaN`, `Inf`, `-Inf`, `0.00001`, `True`, `False`, `"bad_num"`, unknown `doc_id` / `rules`; plus `-0.0` consistency | `PASS` (`ValueError`/exception raised on all invalid inputs; `to_exact_units(-0.0) == 0 == ref.units(-0.0)`) |
| **Large integer values** | Scores `999999.9999` ($\approx 10^{10}$ units, yielding $N_{\mathrm{int}} > 10^{31}$) | `PASS` (exact arbitrary-precision `int` match with `reference.Fraction`) |
| **Supplied `reference.py` fuzzing** | `500` randomized multi-channel trials with duplicates, zeros, rules, and suppressors (`seed=20261209`) | `PASS` (`500/500` exact list and `Fraction` string match) |

---

## 3. Initial Performance Failure & Remediation Evidence Preserved

| Run / Stage | Condition | B0 P95 (ms) | B1 P95 (ms) | B2-A P95 (ms) | B2-B P95 (ms) | Pass `< 50 ms`? |
|---|---|---:|---:|---:|---:|---|
| **`task-592` (Initial)** | Per-candidate `Fraction` sort + unconditional `Decimal` + telemetry inside `route()` + shared process without inter-cell GC | 2.3838 | 5.2209 | 44.7839 | **119.6422** | **NO (`B2-B` FAILED)** |
| **`profile_b2b.py` (`task-597`)** | Standalone `B2-B` open-query stage timing (`500x`): `gate=2.6582`, `ret=1.7988`, `fusion=8.9433` ms mean (`14.5080 ms` P95) | — | — | — | 10.2490 (`gc_off`) | Standalone sub-50ms; fusion bottleneck isolated |
| **`profile_units_vs_frac.py`** | Micro-benchmark (`500x`): `units=0.5144`, `Fraction=1.3812`, `ExactInt=0.0801` ms mean | — | — | — | — | `17.2x` sort speedup proved |
| **`task-608` (Corrected)** | Common-denominator `ExactInt` sort + `_route_core(collect_diagnostics=False)` + `0.0` numeric fast-path + inter-cell `gc.collect()` | **3.2858** | **6.7282** | **7.0519** | **7.4600** | **YES (`4/4` PASS)** |

---

## 4. Empirical Latency Outlier Analysis (`B2-B max = 1125.0271 ms`)

Per audit guidelines, this section strictly separates directly measured observations from unmeasured causes. All outliers remain retained in nearest-rank `P95` indexing ($\lceil 0.95 \times 8000 \rceil - 1 = 7599$).

### 4.1 Directly Known Facts (`[DIRECT_MEASURED]`)

1. Across all `task-592` (`152.2596 ms` in `B0`, `869.9268 ms` in `B1`, `1138.7352 ms` in `B2-A`, `1385.6770 ms` in `B2-B`), `task-597` (`937.6488 ms` `gc_enabled` vs `1497.0541 ms` `gc_disabled_loop` in standalone `B2-B`), and `task-608` (`574.4149 ms` `B0`, `354.1496 ms` `B1`, `404.2011 ms` `B2-A`, `1125.0271 ms` `B2-B`), **large rare single-call max spikes (`> 150 ms`) occurred in every cell including pure-RRF `B0` and regardless of `gc.disable()`**.
2. In `task-608`, `99%` of all `8,000` `B2-B` timed calls completed in `<= 14.6162 ms` (`P50 = 0.8799 ms`, `P90 = 5.3760 ms`, `P95 = 7.4600 ms`, `P99 = 14.6162 ms`, `mean = 2.9017 ms`), proving the `1125.0271 ms` maximum is an extreme tail event (< 1% of calls) rather than sustained algorithmic complexity growth (`O(FN + N log N)` over `N = 95`).
3. No infinite loop, network call, or file I/O occurred inside `route()` (verified by `test_07_no_runtime_writes_or_network_during_routing`).

### 4.2 Unresolved / Unknowns (`[UNVERIFIED]`)

- **Which prompt/iteration caused `1125.0271 ms`:** `benchmark_smoke_b0_b2.py` sorts latency values without storing `(prompt_index, repetition_index)` metadata alongside each nanosecond measurement.
- **System-level cause:** No OS kernel ETW trace, process CPU contention counter, thread preemption count, memory page-fault counter, or thermal/frequency log was collected during `task-592`, `task-597`, or `task-608`. Therefore, **operating-system scheduling preemption, background host interference, memory allocator expansion, or hardware clock throttling are NOT empirically established as causes** and are left explicitly unattributed.
- **Garbage collection inside the loop:** In `task-597`, single-call `max` spikes occurred both with Python GC enabled (`937.6488 ms`) and with Python GC disabled (`1497.0541 ms`), establishing that cyclic GC collection during the loop is not necessary for tail spikes to occur, while not establishing what host event triggered them.
