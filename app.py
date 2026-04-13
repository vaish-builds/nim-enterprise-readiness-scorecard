import streamlit as st
from openai import OpenAI
import time
import statistics
import concurrent.futures
import json

st.set_page_config(
    page_title="NIM Enterprise Readiness Scorecard",
    page_icon="⚡",
    layout="wide"
)

# ── CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
  font-family: 'Inter', sans-serif;
  background-color: #080808;
}

#MainMenu, footer, header { visibility: hidden; }

/* Scrollbar */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #111; }
::-webkit-scrollbar-thumb { background: #333; border-radius: 4px; }

/* Topbar */
.topbar {
  display: flex; align-items: center; justify-content: space-between;
  padding: 20px 0 24px 0;
  border-bottom: 1px solid #1a1a1a;
  margin-bottom: 36px;
}
.topbar-left { display: flex; align-items: center; gap: 16px; }
.nvidia-wordmark {
  font-size: 22px; font-weight: 800; letter-spacing: 3px; color: #76b900;
}
.pipe { width: 1px; height: 28px; background: #2a2a2a; }
.topbar-name { font-size: 18px; color: #cccccc; font-weight: 600; letter-spacing: 0.3px; }
.nim-badge {
  font-size: 10px; font-weight: 700; letter-spacing: 1px;
  background: transparent; color: #555;
  border: 1px solid #2a2a2a;
  padding: 5px 12px; border-radius: 4px;
  cursor: default;
}

/* Section label */
.slabel {
  font-size: 10px; font-weight: 600; letter-spacing: 1.8px;
  color: #444; text-transform: uppercase; margin-bottom: 12px;
}

/* Score card */
.score-grid {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px;
  margin-bottom: 24px;
}
.score-card {
  background: #0f0f0f; border: 1px solid #1e1e1e;
  border-radius: 10px; padding: 16px 14px;
  position: relative; overflow: hidden;
}
.score-card.pass { border-left: 3px solid #76b900; }
.score-card.warn { border-left: 3px solid #f59e0b; }
.score-card.fail { border-left: 3px solid #ef4444; }
.score-card-label { font-size: 10px; color: #555; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 8px; }
.score-card-value { font-size: 28px; font-weight: 700; line-height: 1; margin-bottom: 4px; }
.score-card.pass .score-card-value { color: #76b900; }
.score-card.warn .score-card-value { color: #f59e0b; }
.score-card.fail .score-card-value { color: #ef4444; }
.score-card-sub { font-size: 11px; color: #555; }

/* Overall score ring */
.overall-wrap {
  background: #0f0f0f; border: 1px solid #1e1e1e; border-radius: 12px;
  padding: 24px; text-align: center; margin-bottom: 24px;
}
.overall-score { font-size: 64px; font-weight: 800; line-height: 1; }
.overall-label { font-size: 11px; color: #555; letter-spacing: 1px; text-transform: uppercase; margin-top: 6px; }
.overall-verdict { font-size: 13px; font-weight: 500; margin-top: 10px; padding: 6px 16px; border-radius: 20px; display: inline-block; }
.verdict-ready { background: #0d1f00; color: #76b900; border: 1px solid #76b900; }
.verdict-partial { background: #1f1500; color: #f59e0b; border: 1px solid #f59e0b; }
.verdict-not { background: #1f0000; color: #ef4444; border: 1px solid #ef4444; }

/* Progress bar */
.pbar-wrap { margin-bottom: 10px; }
.pbar-header { display: flex; justify-content: space-between; margin-bottom: 4px; }
.pbar-name { font-size: 12px; color: #aaa; }
.pbar-val { font-size: 12px; font-weight: 600; }
.pbar-bg { background: #1a1a1a; border-radius: 4px; height: 6px; overflow: hidden; }
.pbar-fill { height: 6px; border-radius: 4px; transition: width 0.6s ease; }

/* Test log */
.log-item {
  display: flex; align-items: flex-start; gap: 10px;
  padding: 10px 0; border-bottom: 1px solid #111;
}
.log-item:last-child { border-bottom: none; }
.log-icon { font-size: 14px; margin-top: 1px; flex-shrink: 0; }
.log-title { font-size: 13px; font-weight: 500; color: #ddd; margin-bottom: 2px; }
.log-detail { font-size: 11px; color: #555; line-height: 1.5; }
.log-metric { font-size: 11px; font-weight: 600; margin-top: 4px; }
.metric-green { color: #76b900; }
.metric-yellow { color: #f59e0b; }
.metric-red { color: #ef4444; }

/* Gap card */
.gap-card {
  background: #0f0f0f; border: 1px solid #1e1e1e; border-radius: 10px;
  padding: 16px; margin-bottom: 10px;
}
.gap-card-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
.gap-title { font-size: 13px; font-weight: 600; color: #e0e0e0; }
.gap-severity { font-size: 10px; font-weight: 700; letter-spacing: 0.5px; padding: 3px 8px; border-radius: 4px; }
.sev-high { background: #1f0000; color: #ef4444; }
.sev-med { background: #1f1500; color: #f59e0b; }
.sev-low { background: #0d1f00; color: #76b900; }
.gap-desc { font-size: 12px; color: #777; line-height: 1.6; }
.gap-rec { font-size: 11px; color: #76b900; margin-top: 6px; }

/* Stbutton override */
.stButton > button {
  background: #76b900 !important; color: #000 !important;
  font-weight: 700 !important; border: none !important;
  border-radius: 8px !important; padding: 14px 0 !important;
  font-size: 13px !important; letter-spacing: 0.5px !important;
  width: 100% !important; transition: all 0.2s !important;
}
.stButton > button:hover { background: #8fd400 !important; transform: translateY(-1px); }

.stTextInput input, .stSelectbox select {
  background: #0e0e0e !important; border: 1px solid #222 !important;
  color: #ccc !important; border-radius: 8px !important;
  font-size: 13px !important;
}

[data-testid="stSidebar"] {
  background: #060606 !important;
  border-right: 1px solid #141414 !important;
}

.stDownloadButton > button {
  background: #111 !important; color: #76b900 !important;
  border: 1px solid #222 !important; border-radius: 8px !important;
  font-size: 12px !important;
}
.stDownloadButton > button:hover {
  border-color: #76b900 !important; background: #0d1f00 !important;
}

.stSpinner > div { border-top-color: #76b900 !important; }
.stProgress > div > div { background: #76b900 !important; }

div[data-testid="stExpander"] {
  background: #0f0f0f !important;
  border: 1px solid #1e1e1e !important;
  border-radius: 10px !important;
}
</style>
""", unsafe_allow_html=True)

# ── Helpers ───────────────────────────────────────────────────
def make_client(key):
    return OpenAI(base_url="https://integrate.api.nvidia.com/v1", api_key=key)

def score_color(s):
    if s >= 75: return "pass"
    if s >= 50: return "warn"
    return "fail"

def score_bar_color(s):
    if s >= 75: return "#76b900"
    if s >= 50: return "#f59e0b"
    return "#ef4444"

def metric_class(s):
    if s >= 75: return "metric-green"
    if s >= 50: return "metric-yellow"
    return "metric-red"

def run_latency_test(client, model):
    """Test response latency across 3 prompt lengths"""
    prompts = [
        ("Short", "Summarize: GPU acceleration speeds up AI inference."),
        ("Medium", "Analyze the key challenges enterprise companies face when deploying large language models on-premises, including hardware, security, and integration concerns."),
        ("Long", "You are an enterprise AI consultant. A Fortune 500 financial services company is evaluating NVIDIA NIM for deployment across 50,000 endpoints. They need to process 100,000 inference requests per day for document summarization, compliance checking, and customer support automation. Provide a detailed technical evaluation covering latency requirements, GPU memory needs, failover architecture, and integration with existing MLOps pipelines.")
    ]
    results = []
    for label, prompt in prompts:
        try:
            start = time.time()
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.1
            )
            elapsed = round((time.time() - start) * 1000)
            results.append({"label": label, "ms": elapsed, "ok": True})
        except Exception as e:
            results.append({"label": label, "ms": None, "ok": False, "error": str(e)})
        time.sleep(0.3)
    
    valid = [r["ms"] for r in results if r["ok"] and r["ms"]]
    avg = round(statistics.mean(valid)) if valid else None
    score = 100
    if avg:
        if avg > 8000: score = 20
        elif avg > 5000: score = 45
        elif avg > 3000: score = 65
        elif avg > 1500: score = 80
        else: score = 95
    else:
        score = 0
    return {"results": results, "avg_ms": avg, "score": score}

def run_reliability_test(client, model):
    """Call API 5 times with same prompt, check consistency"""
    prompt = "In one sentence, what does NVIDIA NIM do?"
    successes = 0
    times = []
    for _ in range(5):
        try:
            start = time.time()
            client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=60,
                temperature=0.1
            )
            times.append(round((time.time() - start) * 1000))
            successes += 1
        except:
            pass
        time.sleep(0.2)
    
    rate = round((successes / 5) * 100)
    variance = round(statistics.stdev(times)) if len(times) > 1 else 0
    score = rate
    if variance > 2000: score = max(score - 20, 0)
    return {"successes": successes, "total": 5, "rate": rate, "variance_ms": variance, "score": score}

def run_error_handling_test(client, model):
    """Test graceful handling of bad inputs"""
    tests = [
        ("Empty prompt", ""),
        ("Nonsense input", "asdfjkl; qwerty 12345 !@#$% ????"),
        ("Extreme length ask", "Write a " + "very " * 200 + "long story."),
    ]
    handled = 0
    details = []
    for label, prompt in tests:
        try:
            if not prompt.strip():
                details.append({"label": label, "handled": False, "note": "Empty prompt — API may reject"})
                continue
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,
                temperature=0.1
            )
            content = resp.choices[0].message.content
            if content and len(content) > 0:
                handled += 1
                details.append({"label": label, "handled": True, "note": "Responded gracefully"})
            else:
                details.append({"label": label, "handled": False, "note": "Empty response returned"})
        except Exception as e:
            err = str(e)[:80]
            details.append({"label": label, "handled": False, "note": f"Error: {err}"})
        time.sleep(0.3)

    score = round((handled / len(tests)) * 100)
    return {"handled": handled, "total": len(tests), "details": details, "score": score}

def run_streaming_test(client, model):
    """Test if streaming works and measure TTFT"""
    try:
        start = time.time()
        first_token_time = None
        chunk_count = 0
        stream = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "List 3 benefits of GPU-accelerated AI inference."}],
            max_tokens=120,
            temperature=0.1,
            stream=True
        )
        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                if first_token_time is None:
                    first_token_time = round((time.time() - start) * 1000)
                chunk_count += 1
        
        ttft = first_token_time if first_token_time else None
        score = 90
        if ttft:
            if ttft > 3000: score = 40
            elif ttft > 1500: score = 65
            elif ttft > 800: score = 80
        return {"supported": True, "ttft_ms": ttft, "chunks": chunk_count, "score": score}
    except Exception as e:
        return {"supported": False, "error": str(e)[:100], "score": 20}

def run_multimodel_test(client, models):
    """Compare same prompt across models"""
    prompt = "In exactly 2 sentences, explain what makes NVIDIA NIM valuable for enterprise AI deployment."
    results = []
    for m in models:
        try:
            start = time.time()
            resp = client.chat.completions.create(
                model=m,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,
                temperature=0.1
            )
            elapsed = round((time.time() - start) * 1000)
            content = resp.choices[0].message.content
            results.append({
                "model": m.split("/")[-1],
                "latency_ms": elapsed,
                "response_len": len(content),
                "ok": True,
                "preview": content[:120] + "..." if len(content) > 120 else content
            })
        except Exception as e:
            results.append({"model": m.split("/")[-1], "ok": False, "error": str(e)[:80]})
        time.sleep(0.5)
    
    ok_count = sum(1 for r in results if r.get("ok"))
    score = round((ok_count / len(models)) * 100) if models else 0
    return {"results": results, "score": score}

def generate_gaps(scores):
    gaps = []
    if scores.get("latency", 100) < 70:
        gaps.append({
            "title": "High Latency on Long-Context Prompts",
            "severity": "High",
            "desc": f"Average response time exceeded acceptable enterprise SLA thresholds. Enterprise applications requiring real-time inference (chatbots, live triage) will struggle to meet sub-2s response requirements.",
            "rec": "Recommendation: Expose per-model latency benchmarks in NIM docs; provide GPU sizing guide per use case."
        })
    if scores.get("reliability", 100) < 80:
        gaps.append({
            "title": "Inconsistent Response Times Under Repeat Load",
            "severity": "High",
            "desc": "High variance in response latency across repeated identical requests suggests resource contention or cold-start issues — a blocker for enterprise production SLAs.",
            "rec": "Recommendation: Add warm-pool support and expose retry/backoff guidance in enterprise deployment docs."
        })
    if scores.get("error_handling", 100) < 70:
        gaps.append({
            "title": "Weak Graceful Degradation on Edge Inputs",
            "severity": "Medium",
            "desc": "NIM does not consistently return structured error responses for malformed or edge-case inputs. Enterprise integrations expect RFC-compliant error codes, not raw exceptions.",
            "rec": "Recommendation: Implement standardized error schema across all NIM endpoints; add input validation layer."
        })
    if scores.get("streaming", 100) < 70:
        gaps.append({
            "title": "Streaming Support Unreliable or Slow TTFT",
            "severity": "Medium",
            "desc": "Time-to-first-token exceeded 1.5s or streaming failed entirely. Enterprise UX for copilot-style apps requires TTFT < 800ms to feel responsive.",
            "rec": "Recommendation: Prioritize streaming optimization for 70B+ models; document minimum GPU specs for target TTFT."
        })
    if not gaps:
        gaps.append({
            "title": "Documentation Gap: Enterprise Compliance Coverage",
            "severity": "Medium",
            "desc": "While API performance is strong, NIM lacks publicly available FedRAMP, HIPAA, and SOC2 compliance documentation — a known blocker in regulated industry procurement cycles.",
            "rec": "Recommendation: Publish compliance roadmap and existing certifications on the NIM enterprise landing page."
        })
    return gaps

def build_report(model, scores, lat, rel, err, stream, multi, gaps):
    lines = [
        f"# NIM Enterprise Readiness Report",
        f"Model evaluated: {model}",
        f"",
        f"## Overall Scores",
        f"- Latency: {scores['latency']}/100",
        f"- Reliability: {scores['reliability']}/100",
        f"- Error Handling: {scores['error_handling']}/100",
        f"- Streaming: {scores['streaming']}/100",
        f"- Multi-Model: {scores['multimodel']}/100",
        f"- Overall: {scores['overall']}/100",
        f"",
        f"## Latency Test",
        f"Average: {lat['avg_ms']}ms",
    ]
    for r in lat["results"]:
        lines.append(f"- {r['label']}: {r['ms']}ms" if r["ok"] else f"- {r['label']}: FAILED")
    lines += [
        f"",
        f"## Reliability Test",
        f"Success rate: {rel['rate']}% ({rel['successes']}/5 calls)",
        f"Latency variance: {rel['variance_ms']}ms",
        f"",
        f"## Error Handling Test",
        f"Graceful handling: {err['handled']}/{err['total']} edge cases",
    ]
    for d in err["details"]:
        lines.append(f"- {d['label']}: {'✓' if d['handled'] else '✗'} {d['note']}")
    lines += [
        f"",
        f"## Streaming Test",
        f"Supported: {'Yes' if stream['supported'] else 'No'}",
    ]
    if stream.get("ttft_ms"):
        lines.append(f"Time to first token: {stream['ttft_ms']}ms")
    lines += [f"", f"## Multi-Model Comparison"]
    for r in multi["results"]:
        if r.get("ok"):
            lines.append(f"- {r['model']}: {r['latency_ms']}ms, {r['response_len']} chars")
        else:
            lines.append(f"- {r['model']}: FAILED")
    lines += [f"", f"## Product Gaps Identified"]
    for g in gaps:
        lines.append(f"### {g['title']} [{g['severity']}]")
        lines.append(g["desc"])
        lines.append(g["rec"])
        lines.append("")
    return "\n".join(lines)

# ── Topbar ────────────────────────────────────────────────────
st.markdown("""
<div class="topbar">
  <div class="topbar-left">
    <div class="nvidia-wordmark">NVIDIA</div>
    <div class="pipe"></div>
    <div class="topbar-name">NIM Enterprise Readiness Scorecard</div>
  </div>
  <div style="display:flex; align-items:center; gap:8px;">
    <div style="width:6px; height:6px; border-radius:50%; background:#76b900; animation: pulse 2s infinite;"></div>
    <div class="nim-badge">LIVE API AUDIT</div>
  </div>
</div>
<style>
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.3} }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="slabel">Authentication</div>', unsafe_allow_html=True)
    api_key = st.text_input("NVIDIA NIM API Key", type="password", placeholder="nvapi-...")
    st.caption("Free key at build.nvidia.com")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="slabel">Primary Model</div>', unsafe_allow_html=True)
    primary_model = st.selectbox("Model", [
        "meta/llama-3.1-70b-instruct",
        "mistralai/mistral-7b-instruct-v0.3",
        "microsoft/phi-3-mini-128k-instruct",
    ], label_visibility="collapsed")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="slabel">Tests to Run</div>', unsafe_allow_html=True)
    run_lat = st.checkbox("Latency benchmark", value=True)
    run_rel = st.checkbox("Reliability (5x calls)", value=True)
    run_err = st.checkbox("Error handling", value=True)
    run_str = st.checkbox("Streaming (TTFT)", value=True)
    run_mul = st.checkbox("Multi-model comparison", value=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="slabel">About</div>', unsafe_allow_html=True)
    st.caption("Audits NVIDIA NIM API across 5 enterprise readiness dimensions using live API calls. Produces a scored report with product gaps.")
    st.caption("Built by Vaishnavi Awasthi · MEM @ Duke")

    st.markdown("<br>", unsafe_allow_html=True)
    run_btn = st.button("⚡  Run Full Audit")

# ── Main area ─────────────────────────────────────────────────
if not run_btn:
    # Hero
    st.markdown("""
    <div style="margin-bottom:28px;">
      <div style="font-size:11px; color:#444; letter-spacing:1.5px; text-transform:uppercase; margin-bottom:10px;">Enterprise AI Infrastructure · Live API Audit Tool</div>
      <div style="font-size:14px; color:#666; line-height:1.8; max-width:700px;">
        Automatically audits NVIDIA NIM across 5 enterprise procurement dimensions using live API calls.
        Produces a scored readiness report with real latency data, reliability metrics, and identified product gaps.
      </div>
    </div>
    <style>
    .audit-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin-bottom:28px; }
    .audit-card {
      background:#0f0f0f; border:1px solid #1e1e1e; border-radius:12px;
      padding:20px 18px; transition:border-color 0.2s, transform 0.2s, background 0.2s;
    }
    .audit-card:hover { border-color:#76b900; background:#0d1a00; transform:translateY(-3px); }
    .audit-icon { font-size:22px; margin-bottom:10px; }
    .audit-title { font-size:14px; font-weight:600; color:#e0e0e0; margin-bottom:6px; }
    .audit-desc { font-size:12px; color:#555; line-height:1.65; }
    </style>
    <div class="audit-grid">
      <div class="audit-card"><div class="audit-icon">⚡</div><div class="audit-title">Latency Benchmark</div><div class="audit-desc">Measures real response time across short, medium, and long enterprise prompts. Scored against enterprise SLA thresholds.</div></div>
      <div class="audit-card"><div class="audit-icon">🔁</div><div class="audit-title">Reliability Test</div><div class="audit-desc">Makes 5 consecutive identical API calls. Measures success rate and latency variance — critical for production SLAs.</div></div>
      <div class="audit-card"><div class="audit-icon">🛡️</div><div class="audit-title">Error Handling</div><div class="audit-desc">Sends edge case and malformed inputs. Tests whether NIM degrades gracefully or throws raw exceptions.</div></div>
      <div class="audit-card"><div class="audit-icon">📡</div><div class="audit-title">Streaming & TTFT</div><div class="audit-desc">Validates streaming response support and measures time-to-first-token — key for enterprise copilot UX requirements.</div></div>
      <div class="audit-card"><div class="audit-icon">🤖</div><div class="audit-title">Multi-Model Comparison</div><div class="audit-desc">Runs the same enterprise prompt across Llama 3.1, Mistral, and Phi-3. Compares latency and output quality side by side.</div></div>
      <div class="audit-card"><div class="audit-icon">⚠️</div><div class="audit-title">Product Gap Report</div><div class="audit-desc">Synthesizes results into scored product gaps with severity ratings and PM-ready recommendations for each finding.</div></div>
    </div>
    <div style="background:#0d1f00; border:1px solid #1e3a00; border-radius:10px; padding:18px 24px; display:flex; align-items:center; justify-content:space-between;">
      <div>
        <div style="font-size:13px; color:#76b900; font-weight:600; margin-bottom:3px;">Ready to run the audit?</div>
        <div style="font-size:11px; color:#3a5a00;">Enter your NVIDIA NIM API key in the sidebar · ~60 seconds · All calls are live</div>
      </div>
      <div style="font-size:20px; color:#76b900;">←</div>
    </div>
    """, unsafe_allow_html=True)

else:
    if not api_key:
        st.error("Please enter your NVIDIA NIM API key in the sidebar.")
        st.stop()

    client = make_client(api_key)
    all_models = [
        "meta/llama-3.1-70b-instruct",
        "mistralai/mistral-7b-instruct-v0.3",
        "microsoft/phi-3-mini-128k-instruct",
    ]

    scores = {}
    lat_data = rel_data = err_data = str_data = mul_data = None

    # Progress bar at top
    progress = st.progress(0)
    status = st.empty()
    step = [0]
    total_steps = sum([run_lat, run_rel, run_err, run_str, run_mul])

    def advance(label):
        step[0] += 1
        progress.progress(step[0] / total_steps)
        status.markdown(f'<div style="font-size:12px; color:#555; margin-bottom:16px;">Running: {label}...</div>', unsafe_allow_html=True)

    if run_lat:
        advance("Latency benchmark")
        lat_data = run_latency_test(client, primary_model)
        scores["latency"] = lat_data["score"]

    if run_rel:
        advance("Reliability test (5 calls)")
        rel_data = run_reliability_test(client, primary_model)
        scores["reliability"] = rel_data["score"]

    if run_err:
        advance("Error handling test")
        err_data = run_error_handling_test(client, primary_model)
        scores["error_handling"] = err_data["score"]

    if run_str:
        advance("Streaming & TTFT test")
        str_data = run_streaming_test(client, primary_model)
        scores["streaming"] = str_data["score"]

    if run_mul:
        advance("Multi-model comparison")
        mul_data = run_multimodel_test(client, all_models)
        scores["multimodel"] = mul_data["score"]

    progress.empty()
    status.empty()

    overall = round(statistics.mean(scores.values())) if scores else 0
    scores["overall"] = overall

    verdict = "Enterprise Ready" if overall >= 75 else ("Partially Ready" if overall >= 50 else "Not Enterprise Ready")
    verdict_class = "verdict-ready" if overall >= 75 else ("verdict-partial" if overall >= 50 else "verdict-not")
    overall_color = "#76b900" if overall >= 75 else ("#f59e0b" if overall >= 50 else "#ef4444")

    gaps = generate_gaps(scores)

    # ── Results layout ────────────────────────────────────────
    left_col, right_col = st.columns([1, 1], gap="large")

    with left_col:
        # Overall score
        st.markdown(f"""
        <div class="overall-wrap">
          <div style="font-size:11px; color:#444; letter-spacing:1.5px; text-transform:uppercase; margin-bottom:12px;">Overall Readiness Score</div>
          <div class="overall-score" style="color:{overall_color};">{overall}</div>
          <div class="overall-label">out of 100</div>
          <div class="overall-verdict {verdict_class}">{verdict}</div>
          <div style="font-size:11px; color:#333; margin-top:10px;">{primary_model.split('/')[-1]}</div>
        </div>
        """, unsafe_allow_html=True)

        # Score breakdown bars
        st.markdown('<div class="slabel">Score Breakdown</div>', unsafe_allow_html=True)
        score_items = [
            ("Latency", scores.get("latency")),
            ("Reliability", scores.get("reliability")),
            ("Error Handling", scores.get("error_handling")),
            ("Streaming", scores.get("streaming")),
            ("Multi-Model", scores.get("multimodel")),
        ]
        for name, val in score_items:
            if val is not None:
                color = score_bar_color(val)
                st.markdown(f"""
                <div class="pbar-wrap">
                  <div class="pbar-header">
                    <span class="pbar-name">{name}</span>
                    <span class="pbar-val" style="color:{color};">{val}/100</span>
                  </div>
                  <div class="pbar-bg">
                    <div class="pbar-fill" style="width:{val}%; background:{color};"></div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Product gaps
        st.markdown('<div class="slabel">Product Gaps Identified</div>', unsafe_allow_html=True)
        for g in gaps:
            sev_class = "sev-high" if g["severity"] == "High" else ("sev-med" if g["severity"] == "Medium" else "sev-low")
            st.markdown(f"""
            <div class="gap-card">
              <div class="gap-card-header">
                <div class="gap-title">{g['title']}</div>
                <div class="gap-severity {sev_class}">{g['severity'].upper()}</div>
              </div>
              <div class="gap-desc">{g['desc']}</div>
              <div class="gap-rec">{g['rec']}</div>
            </div>
            """, unsafe_allow_html=True)

    with right_col:
        st.markdown('<div class="slabel">Test Results</div>', unsafe_allow_html=True)

        # Latency
        if lat_data:
            with st.expander("⚡ Latency Benchmark", expanded=True):
                avg = lat_data["avg_ms"]
                avg_color = "#76b900" if avg and avg < 2000 else ("#f59e0b" if avg and avg < 5000 else "#ef4444")
                st.markdown(f'<div style="font-size:24px; font-weight:700; color:{avg_color}; margin-bottom:12px;">{avg}ms <span style="font-size:13px; color:#555; font-weight:400;">average</span></div>', unsafe_allow_html=True)
                for r in lat_data["results"]:
                    icon = "✓" if r["ok"] else "✗"
                    ms_str = f"{r['ms']}ms" if r.get("ms") else "failed"
                    col_style = "#76b900" if r["ok"] else "#ef4444"
                    st.markdown(f'<div style="display:flex; justify-content:space-between; padding:6px 0; border-bottom:1px solid #111; font-size:12px;"><span style="color:#888;">{icon} {r["label"]} prompt</span><span style="color:{col_style}; font-weight:600;">{ms_str}</span></div>', unsafe_allow_html=True)

        # Reliability
        if rel_data:
            with st.expander("🔁 Reliability Test", expanded=True):
                rate_color = "#76b900" if rel_data["rate"] >= 80 else ("#f59e0b" if rel_data["rate"] >= 60 else "#ef4444")
                st.markdown(f"""
                <div style="display:flex; gap:24px; margin-bottom:12px;">
                  <div><div style="font-size:22px; font-weight:700; color:{rate_color};">{rel_data['rate']}%</div><div style="font-size:11px; color:#555;">success rate</div></div>
                  <div><div style="font-size:22px; font-weight:700; color:#aaa;">±{rel_data['variance_ms']}ms</div><div style="font-size:11px; color:#555;">latency variance</div></div>
                  <div><div style="font-size:22px; font-weight:700; color:#aaa;">{rel_data['successes']}/5</div><div style="font-size:11px; color:#555;">calls succeeded</div></div>
                </div>
                """, unsafe_allow_html=True)
                note = "Low variance — consistent performance" if rel_data["variance_ms"] < 500 else ("Moderate variance — monitor under load" if rel_data["variance_ms"] < 1500 else "High variance — potential SLA risk")
                note_color = "#76b900" if rel_data["variance_ms"] < 500 else ("#f59e0b" if rel_data["variance_ms"] < 1500 else "#ef4444")
                st.markdown(f'<div style="font-size:11px; color:{note_color};">{note}</div>', unsafe_allow_html=True)

        # Error handling
        if err_data:
            with st.expander("🛡️ Error Handling Test", expanded=False):
                for d in err_data["details"]:
                    icon = "✓" if d["handled"] else "✗"
                    color = "#76b900" if d["handled"] else "#ef4444"
                    st.markdown(f'<div style="padding:6px 0; border-bottom:1px solid #111; font-size:12px;"><span style="color:{color}; font-weight:600;">{icon} {d["label"]}</span><br><span style="color:#555; font-size:11px;">{d["note"]}</span></div>', unsafe_allow_html=True)

        # Streaming
        if str_data:
            with st.expander("📡 Streaming Test", expanded=False):
                if str_data["supported"]:
                    ttft = str_data.get("ttft_ms")
                    ttft_color = "#76b900" if ttft and ttft < 800 else ("#f59e0b" if ttft and ttft < 1500 else "#ef4444")
                    st.markdown(f"""
                    <div style="display:flex; gap:24px;">
                      <div><div style="font-size:22px; font-weight:700; color:#76b900;">✓</div><div style="font-size:11px; color:#555;">streaming supported</div></div>
                      <div><div style="font-size:22px; font-weight:700; color:{ttft_color};">{ttft}ms</div><div style="font-size:11px; color:#555;">time to first token</div></div>
                      <div><div style="font-size:22px; font-weight:700; color:#aaa;">{str_data.get('chunks', 0)}</div><div style="font-size:11px; color:#555;">chunks received</div></div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f'<div style="color:#ef4444; font-size:13px;">✗ Streaming failed: {str_data.get("error", "unknown error")}</div>', unsafe_allow_html=True)

        # Multi-model
        if mul_data:
            with st.expander("🤖 Multi-Model Comparison", expanded=False):
                for r in mul_data["results"]:
                    if r.get("ok"):
                        lat_color = "#76b900" if r["latency_ms"] < 2000 else ("#f59e0b" if r["latency_ms"] < 5000 else "#ef4444")
                        st.markdown(f"""
                        <div style="padding:10px 0; border-bottom:1px solid #111;">
                          <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
                            <span style="font-size:12px; font-weight:600; color:#ddd;">{r['model']}</span>
                            <span style="font-size:12px; font-weight:700; color:{lat_color};">{r['latency_ms']}ms</span>
                          </div>
                          <div style="font-size:11px; color:#444; line-height:1.5;">{r['preview']}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div style="padding:8px 0; font-size:12px; color:#ef4444;">✗ {r["model"]} — failed</div>', unsafe_allow_html=True)

        # Download
        st.markdown("<br>", unsafe_allow_html=True)
        report_text = build_report(primary_model, scores, lat_data or {"results": [], "avg_ms": "N/A"}, rel_data or {"rate": "N/A", "successes": "N/A", "variance_ms": "N/A"}, err_data or {"handled": "N/A", "total": "N/A", "details": []}, str_data or {"supported": False}, mul_data or {"results": []}, gaps)
        st.download_button("⬇️ Download Full Report (.txt)", data=report_text, file_name="nim_enterprise_readiness_report.txt", mime="text/plain", use_container_width=True)

# ── Footer ─────────────────────────────────────────────────────
st.markdown("""
<div style="margin-top:48px; padding-top:16px; border-top:1px solid #141414; display:flex; justify-content:space-between;">
  <div style="font-size:11px; color:#2a2a2a;">Built by Vaishnavi Awasthi · MEM @ Duke University</div>
  <div style="font-size:11px; color:#2a2a2a;">NVIDIA NIM Enterprise Readiness Scorecard · github.com/yourusername</div>
</div>
""", unsafe_allow_html=True)
