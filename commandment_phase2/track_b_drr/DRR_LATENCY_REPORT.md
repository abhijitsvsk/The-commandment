# THE COMMANDMENT — TRACK B DRR HISTORICAL REGRESSION LATENCY & OUTLIER REPORT

**Protocol Schedule ([Rev2 §5](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/DRR_PROPOSED_HISTORICAL_REGRESSION_PROTOCOL_REV2.md)):** `80` unrecorded warmup calls (`Frozen_Phase2`) + `370` historical dev prompts × `22` repetitions = **`8,140` timed `.route()` calls** per configuration; `time.perf_counter_ns()`; GC disabled during timed loop and restored via `finally`; inter-config `gc.collect()` outside timed loops; nearest-rank indexing `ceil(p * 8140) - 1` (**`P95` index = `7732`**); all outliers retained.  
**Environment Verified:** Python `3.14.2 (tags/v3.14.2:df79316, Dec 5 2025, 17:18:21) [MSC v.1944 64 bit (AMD64)]`, `Windows-11-10.0.26300-SP0`, `AMD64`, `Intel64 Family 6 Model 170 Stepping 4, GenuineIntel`, single-thread CPU.

---

## 1. Complete Latency Summary Table (`N = 8,140` per Cell, Index `7732` for P95)

| Config ID | Cold Start (ms) | Mean (ms) | P50 (`idx 4069`, ms) | P90 (`idx 7325`, ms) | **P95 (`idx 7732`, ms)** | P99 (`idx 8058`, ms) | Max (ms, retained) | Tail `>10 / >50 / >100 / >500 ms` | Strict `P95 < 50 ms` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| **`B0`** | 0.3541 | 3.9781 | 0.5653 | 2.7700 | **7.7268** | 36.9797 | 1882.4878 | `325 / 67 / 48 / 10` (`56` prompts `>50ms`) | **PASS** |
| **`B1`** | 0.5431 | 2.3832 | 0.6450 | 3.4927 | **6.2882** | 17.6330 | 660.5350 | `192 / 34 / 29 / 2` (`34` prompts `>50ms`) | **PASS** |
| **`B2-A`** | 0.4826 | **1.3156** | **0.5916** | **1.5412** | **3.1305** | **10.1452** | **335.8971** | **`83 / 22 / 14 / 0`** (`21` prompts `>50ms`) | **PASS** |
| **`B2-B`** | 0.3936 | 3.5235 | 0.7261 | 5.8867 | **9.6791** | 34.6041 | 492.6595 | `394 / 72 / 61 / 0` (`59` prompts `>50ms`) | **PASS** |

All four cells comfortably satisfy `P95 < 50.0 ms`, led by **`B2-A`** (`P95 = 3.1305 ms`, `mean = 1.3156 ms`, `P99 = 10.1452 ms`, zero calls above `500 ms`).

---

## 2. Recorded Per-Call Outlier Telemetry (`(prompt_id, rep_idx, elapsed_ns)`)

Top 3 largest retained outliers recorded in each cell from [drr_historical_regression_results.json](file:///d:/Z_shared/Gravity%20needs/decide/commandment_phase2/track_b_drr/historical_regression/drr_historical_regression_results.json):

### `B0` Top 3 Outliers (`max = 1882.4878 ms`)
1. `flat_index = 4792` | `rep = 12` | `VAL1-083` (`REQUIRED_MULTI`, `gate=True`, `reason=RULE`) -> **`1882.4878 ms`**
2. `flat_index = 4799` | `rep = 12` | `VAL1-090` (`CAPABILITY_GAP`, `gate=False`, `reason=EXTERNAL_PROVIDER_UNSUPPORTED`) -> **`1741.3977 ms`**
3. `flat_index = 4396` | `rep = 11` | `VAL1-057` (`REQUIRED_SINGLE`, `gate=False`, `reason=GATE_CLOSED`) -> **`1386.0983 ms`**

### `B1` Top 3 Outliers (`max = 660.5350 ms`)
1. `flat_index = 2630` | `rep = 7` | `PH2-041` (`REQUIRED_SINGLE`, `gate=True`, `reason=RULE`) -> **`660.5350 ms`**
2. `flat_index = 2485` | `rep = 6` | `DEV2-156` (`CROSS_PROVIDER_EDGE`, `gate=False`, `reason=GATE_CLOSED`) -> **`592.0301 ms`**
3. `flat_index = 165` | `rep = 0` | `DEV2-056` (`NEGATIVE_CONTROL`, `gate=False`, `reason=GATE_CLOSED`) -> **`442.3989 ms`**

### `B2-A` Top 3 Outliers (`max = 335.8971 ms`)
1. `flat_index = 1817` | `rep = 4` | `VAL1-068` (`REQUIRED_SINGLE`, `gate=True`, `reason=RULE`) -> **`335.8971 ms`**
2. `flat_index = 3248` | `rep = 8` | `VAL1-019` (`NEGATIVE_CONTROL`, `gate=False`, `reason=GATE_CLOSED`) -> **`221.8573 ms`**
3. `flat_index = 1660` | `rep = 4` | `DEV2-071` (`REQUIRED_SINGLE`, `gate=True`, `reason=RULE`) -> **`199.3620 ms`**

### `B2-B` Top 3 Outliers (`max = 492.6595 ms`)
1. `flat_index = 7348` | `rep = 19` | `VAL1-049` (`REQUIRED_SINGLE`, `gate=True`, `reason=RULE`) -> **`492.6595 ms`**
2. `flat_index = 2778` | `rep = 7` | `DEV2-079` (`REQUIRED_SINGLE`, `gate=True`, `reason=RULE`) -> **`483.0300 ms`**
3. `flat_index = 3936` | `rep = 10` | `DEV2-127` (`REQUIRED_MULTI`, `gate=True`, `reason=RULE`) -> **`379.3443 ms`**

---

## 3. Empirical Outlier Observations vs. Unverified Causes

- **What Is Directly Established:**
  1. **Not Prompt-Specific Algorithmic Cost:** Across `22` identical calls to the same prompts, `P95` remained `3.13–9.68 ms`. Moreover, early-exit `VAL1-090` (`EXTERNAL_PROVIDER_UNSUPPORTED`, which skips all 3 BM25 engines entirely) hit `1741.3977 ms` on `rep = 12` (`flat_index = 4799`), and `GATE_CLOSED` calls (`DEV2-156`, `DEV2-056`, `VAL1-057`, `VAL1-019`) appeared among top outliers in `B0`, `B1`, and `B2-A`.
  2. **Temporal Clustering Inside Sequential Index Runs:** Several peak outliers in `B0` (`flat_index 4783, 4788, 4792, 4799` during `rep 12`), `B1` (`2482, 2485, 2488, 2585, 2615, 2624, 2630` across `rep 6–7`), and `B2-A` (`3232, 3233, 3248` in `rep 8`) cluster closely in wall-clock sequence across unrelated prompt categories and gate branches.
  3. **No Cyclic GC Collection During Timed Loops:** `gc.disable()` was active for all `8,140` timed calls per cell and restored via `finally`.
- **What Remains Unknown / Unverified:** Because OS kernel ETW traces, hardware clock/thermal counters, thread-preemption counts, and host background process telemetry were not recorded, **no causal claim attributing outliers to OS scheduling, background processes, or memory management is made.** All `8,140` observations remain unclipped in nearest-rank percentiles.
