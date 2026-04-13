# ⚡ NIM Enterprise Readiness Scorecard

> A live API audit tool that evaluates NVIDIA NIM inference microservices against the 5 dimensions enterprise procurement teams use to qualify AI infrastructure — and surfaces product gaps with PM-ready recommendations.

**Built by Vaishnavi Awasthi** · MEM @ Duke University · [LinkedIn](https://linkedin.com/in/yourhandle)

---

## What This Is

Enterprise buyers — banks, hospitals, defense contractors — evaluate AI inference infrastructure against a strict checklist before signing: latency SLAs, reliability under load, graceful error handling, streaming support, and multi-model flexibility. No tool existed to run this evaluation automatically against NVIDIA NIM.

This tool does exactly that. It calls the live NIM API, measures real performance data across 5 dimensions, scores each one, identifies product gaps, and outputs a structured Enterprise Readiness Report — the kind an IT director hands to a procurement committee.

---

## Live Audit Results (meta/llama-3.1-70b-instruct)

![NIM Enterprise Readiness Scorecard Results](screenshot-results.png)

| Dimension | Score | Key Finding |
|---|---|---|
| ⚡ Latency | 20/100 | Avg **12,098ms** — 6x above enterprise sub-2s SLA threshold |
| 🔁 Reliability | 80/100 | 100% success rate (5/5) but **±30,899ms variance** — critical SLA risk |
| 🛡️ Error Handling | 67/100 | 2/3 edge cases handled — empty prompt not handled gracefully |
| 📡 Streaming (TTFT) | 90/100 | Excellent — streaming supported, TTFT only **219ms** |
| 🤖 Multi-Model | 100/100 | All 3 models responded — Mistral fastest at 2,332ms |
| **Overall** | **71/100** | **Partially Ready** |

---

## Key Findings

### ✅ What NIM Does Well
- **Streaming is production-ready** — 219ms TTFT is well under the 800ms enterprise threshold. Real-time copilot UX is viable.
- **Multi-model support is solid** — Llama 3.1 70B, Mistral 7B, and Phi-3 Mini all responded successfully. Enterprise teams can swap models without re-architecting.
- **100% API reliability** — zero failed calls across 5 consecutive requests.

### ❌ What Needs Work

**1. Latency is the #1 enterprise blocker — 12,098ms average**
Short (11,171ms), medium (12,572ms), and long (12,552ms) prompts all scored similarly — latency is not prompt-length dependent, which suggests a systemic infrastructure issue, not a model issue. Enterprise SLA threshold is sub-2,000ms for interactive use cases.

**2. Latency variance is a hidden SLA risk — ±30,899ms**
While all 5 reliability calls succeeded (100%), the variance of ±30,899ms means response times are wildly unpredictable. An enterprise application cannot guarantee SLA when a call might take 2 seconds or 60 seconds. This is a production blocker.

**3. Empty prompt not handled gracefully**
The API did not return a structured error response for an empty input — a basic edge case that enterprise middleware expects to handle cleanly.

---

## Product Gaps

### 🔴 HIGH — Latency Exceeds Enterprise SLA Thresholds
Average response latency of 12,098ms is 6x above the 2,000ms threshold for interactive enterprise applications. NIM on shared cloud infrastructure is currently disqualified from real-time use cases including customer support chatbots, live document triage, and AI-assisted ticketing.

**PM Recommendation:** Publish per-model latency benchmarks by GPU configuration in NIM docs. Introduce a dedicated enterprise inference tier with pre-warmed GPU pools to eliminate cold-start delays.

---

### 🔴 HIGH — Extreme Latency Variance Is a Hidden SLA Risk
±30,899ms variance across identical API calls means response times are unpredictable. Even with 100% success rate, enterprise teams cannot build reliable production systems on top of this behavior.

**PM Recommendation:** Expose P50/P95/P99 latency percentiles in NIM monitoring. Add latency consistency SLA commitments to the enterprise tier offering.

---

### 🟡 MEDIUM — Incomplete Error Handling on Empty Inputs
NIM does not return a structured error response for empty prompt inputs — a basic edge case that enterprise integration teams expect to handle predictably. This adds friction during onboarding and integration testing.

**PM Recommendation:** Implement RFC-compliant error schema across all NIM endpoints. Document all error codes and conditions on the developer docs page.

---

## Multi-Model Comparison

| Model | Latency | Response Length | Status |
|---|---|---|---|
| meta/llama-3.1-70b-instruct | 3,572ms | 447 chars | ✓ |
| mistralai/mistral-7b-instruct-v0.3 | 2,332ms | 495 chars | ✓ |
| microsoft/phi-3-mini-128k-instruct | 3,705ms | 476 chars | ✓ |

**Insight:** Mistral 7B is 35% faster than Llama 3.1 70B with comparable output length — making it the better choice for latency-sensitive enterprise workflows where response quality is secondary to speed.

---

## How It Works

```
User enters NIM API key
        ↓
Tool runs 5 live test suites against integrate.api.nvidia.com/v1
        ↓
Each suite produces a score (0–100) based on enterprise thresholds
        ↓
Scores are aggregated into an overall readiness score
        ↓
Product gaps are generated from failing dimensions with PM recommendations
        ↓
Full report downloadable as .txt
```

### Test Suite Details

| Test | What It Measures | Enterprise Threshold |
|---|---|---|
| Latency | Response time across 3 prompt lengths | < 2,000ms average |
| Reliability | Success rate + variance across 5 calls | > 99% success, < 2,000ms variance |
| Error Handling | Graceful degradation on edge inputs | 3/3 structured responses |
| Streaming (TTFT) | Time-to-first-token on streaming request | < 800ms TTFT |
| Multi-Model | Success + latency across 3 NIM models | All models respond |

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI | Streamlit |
| API | NVIDIA NIM — `integrate.api.nvidia.com/v1` |
| Models tested | meta/llama-3.1-70b-instruct, mistralai/mistral-7b-instruct-v0.3, microsoft/phi-3-mini-128k-instruct |
| Language | Python 3.11+ |
| Key libraries | openai, streamlit, statistics, time |

---

## Setup & Run

```bash
# 1. Clone the repo
git clone https://github.com/vaish-builds/nim-enterprise-readiness-scorecard
cd nim-enterprise-readiness-scorecard

# 2. Install dependencies
pip install openai streamlit

# 3. Run
streamlit run app.py
```

Get your free NVIDIA NIM API key at [build.nvidia.com](https://build.nvidia.com). No credit card required.

---

## Why I Built This

While exploring NVIDIA NIM as part of my research into enterprise AI infrastructure, I noticed a gap: NIM's documentation focuses on model capabilities but provides almost no guidance on the criteria enterprise procurement teams actually use to evaluate AI infrastructure — latency SLAs, error handling behavior, streaming performance, and multi-model trade-offs.

This tool automates that evaluation. The findings from my audit — particularly the 12,098ms average latency and ±30,899ms variance — represent real blockers for enterprise adoption that I've documented with PM recommendations in this README and in `PRD.md`.

---

## Files

```
nim-enterprise-readiness-scorecard/
├── app.py       # Main Streamlit application
├── README.md    # This file — audit results and findings
└── PRD.md       # Product gap report with prioritized recommendations
```

---

*Built by Vaishnavi Awasthi · MEM @ Duke University · April 2026*
