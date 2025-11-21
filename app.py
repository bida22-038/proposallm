
import streamlit as st
import json
import os
from groq import Groq
from pydantic import BaseModel, Field, ValidationError, field_validator
from typing import Dict, Any, Union

# ------------------ Glassmorphism + Bubbles CSS (updated per user's request) ------------------
GLASS_CSS = """
<style>
/* Import clean UI font */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');

:root{
  --bg-top: rgba(18,24,40,1);
  --bg-bottom: rgba(6,10,24,1);
  --glass-bg: rgba(255,255,255,0.04);
  --glass-border: rgba(255,255,255,0.12);
  --accent-a: rgba(130,160,255,0.95);
  --accent-b: rgba(100,220,255,0.9);
  --muted: rgba(235,240,255,0.92);
  --muted-dim: rgba(235,240,255,0.72);
  --card-shadow: 0 12px 40px rgba(3,8,30,0.72);
}

/* full-page glass gradient background (mimics frosted glass looking into depth) */
html, body, [data-testid="stAppViewContainer"] {
  height: 100%;
  background: radial-gradient(900px 400px at 10% 10%, rgba(60,70,100,0.12), transparent 8%),
              linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01)),
              linear-gradient(180deg, var(--bg-top), var(--bg-bottom)) !important;
  color: var(--muted) !important;
  font-family: 'Inter', system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial;
}

/* Make Streamlit containers transparent so our glass design shows through */
[data-testid="stAppViewContainer"],
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stSidebar"],
[data-testid="stBlock"],
main[role="main"] {
  background: transparent !important;
  color: var(--muted) !important;
}

/* subtle noise for depth */
body::after{
  content:'';
  position: fixed;
  inset: 0;
  pointer-events: none;
  background-image: radial-gradient(circle at 5% 10%, rgba(255,255,255,0.01), transparent 10%),
                    radial-gradient(circle at 92% 90%, rgba(255,255,255,0.01), transparent 8%);
  mix-blend-mode: overlay;
  z-index: 1;
}

/* Floating glass bubbles (visible and mobile but not distracting) */
#bubbles {
  position: fixed;
  inset: 0;
  z-index: 1;
  pointer-events: none;
  overflow: hidden;
}

/* bubble base */
.bubble {
  position: absolute;
  border-radius: 50%;
  filter: blur(6px) saturate(120%);
  mix-blend-mode: screen;
  box-shadow: 0 8px 60px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.03);
  background: radial-gradient(circle at 25% 25%, rgba(255,255,255,0.14), rgba(255,255,255,0.02));
  border: 1px solid rgba(255,255,255,0.08);
  opacity: 0.18; /* more visible than before, still subtle */
  animation: floaty linear infinite;
}

/* size/position tweaks for variety */
.bubble.b1 { width: 340px; height: 340px; left: 4%; bottom: 6%; animation-duration: 58s; opacity: 0.12; }
.bubble.b2 { width: 220px; height: 220px; right: 6%; top: 12%; animation-duration: 48s; opacity: 0.10; }
.bubble.b3 { width: 160px; height: 160px; left: 40%; top: 6%; animation-duration: 64s; opacity: 0.09; }
.bubble.b4 { width: 260px; height: 260px; right: 20%; bottom: 18%; animation-duration: 54s; opacity: 0.11; }
.bubble.b5 { width: 120px; height: 120px; left: 18%; top: 26%; animation-duration: 46s; opacity: 0.085; }

/* gentle float + subtle sideways movement for mobile feeling */
@keyframes floaty {
  0%   { transform: translate3d(0,0,0) scale(1); }
  25%  { transform: translate3d(12px,-12px,0) scale(1.02); }
  50%  { transform: translate3d(0,-22px,0) scale(1.03); }
  75%  { transform: translate3d(-10px,-12px,0) scale(1.02); }
  100% { transform: translate3d(0,0,0) scale(1); }
}

/* prefer reduced motion respects user settings */
@media (prefers-reduced-motion: reduce) {
  .bubble { animation: none !important; }
}

/* ---------------- Glass Card (inspired by user's snippet, tuned for dark theme) ---------------- */
.glass-card {
  position: relative;
  z-index: 4;
  width: 100%;
  background: linear-gradient(180deg, rgba(255,255,255,0.035), rgba(255,255,255,0.01));
  backdrop-filter: blur(8px) saturate(130%);
  -webkit-backdrop-filter: blur(8px) saturate(130%);
  border-radius: 20px;
  border: 1px solid rgba(255,255,255,0.08); /* subtle but visible */
  box-shadow:
    0 12px 40px rgba(5,8,20,0.65),
    inset 0 1px 0 rgba(255,255,255,0.06),
    inset 0 -1px 0 rgba(255,255,255,0.02),
    inset 0 0 60px 18px rgba(255,255,255,0.02);
  overflow: hidden;
  padding: 18px;
  transition: transform 220ms cubic-bezier(.2,.9,.2,1), box-shadow 220ms;
}

/* horizontal sheen line at top (like user's ::before) */
.glass-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 12%;
  right: 12%;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.8), transparent);
  opacity: 0.05;
}

/* vertical subtle light stroke (like user's ::after) */
.glass-card::after {
  content: '';
  position: absolute;
  top: 4%;
  left: 0;
  width: 1px;
  height: 92%;
  background: linear-gradient(180deg, rgba(255,255,255,0.6), rgba(255,255,255,0.02), rgba(255,255,255,0.2));
  opacity: 0.03;
}

/* lift */
.glass-card:hover { transform: translateY(-6px); box-shadow: 0 28px 64px rgba(5,8,30,0.78); }

/* ---------------- Hero / Header (eye-catching glass title) ---------------- */
.hero {
  position: relative;
  z-index: 5;
  margin-bottom: 18px;
  padding: 18px;
  border-radius: 18px;
  background: linear-gradient(135deg, rgba(120,150,255,0.08), rgba(100,220,255,0.04));
  border: 1px solid rgba(120,150,255,0.12);
  box-shadow: 0 18px 60px rgba(20,30,60,0.6), inset 0 1px 0 rgba(255,255,255,0.02);
  backdrop-filter: blur(6px);
  display: flex;
  align-items: center;
  gap: 18px;
}

/* large glass title */
.hero .title {
  font-weight: 800;
  font-size: 2rem;
  line-height: 1;
  margin: 0;
  letter-spacing: -0.02em;
  color: white;
  background: linear-gradient(90deg, rgba(255,255,255,0.96), rgba(220,230,255,0.98));
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  text-shadow: 0 8px 36px rgba(120,150,255,0.14);
}

/* subtitle */
.hero .subtitle {
  color: var(--muted-dim);
  font-size: 0.95rem;
}

/* decorative badge next to title */
.hero .badge {
  margin-left: auto;
  font-weight: 700;
  font-size: 0.85rem;
  padding: 8px 12px;
  border-radius: 999px;
  background: linear-gradient(90deg, rgba(255,255,255,0.03), rgba(255,255,255,0.01));
  border: 1px solid rgba(255,255,255,0.05);
  color: white;
  box-shadow: 0 10px 30px rgba(120,150,255,0.06);
}

/* ---------------- Buttons: larger, prominent glass CTA ---------------- */
.stButton>button, .streamlit-button {
  font-size: 1.05rem !important;
  padding: 14px 22px !important;
  border-radius: 14px !important;
  font-weight: 700 !important;
  letter-spacing: 0.02em;
  box-shadow: 0 14px 40px rgba(12,20,60,0.6) !important;
  border: 1px solid rgba(120,150,255,0.18) !important;
  color: white !important;
  background: linear-gradient(180deg, rgba(120,150,255,0.14), rgba(120,150,255,0.04)) !important;
}

/* Extra large 'Run analysis' treatment when inside our own container */
.big-cta {
  display: inline-block;
  font-size: 1.12rem;
  padding: 16px 28px;
  border-radius: 18px;
  font-weight: 800;
  background: linear-gradient(90deg, rgba(135,170,255,0.95), rgba(100,220,255,0.9));
  color: #021028;
  border: none;
  box-shadow: 0 22px 48px rgba(30,50,110,0.6);
}

/* small utility styles */
.card-accent {
  height: 6px;
  border-radius: 999px;
  background: linear-gradient(90deg, var(--accent-a), var(--accent-b));
  width: 160px;
  box-shadow: 0 10px 30px rgba(120,150,255,0.08);
  margin-bottom: 14px;
}

/* inputs readable */
textarea, input, .stTextArea>div>div>textarea, .stTextInput>div>input {
  color: var(--muted) !important;
  background: rgba(255,255,255,0.02) !important;
  border: 1px solid rgba(255,255,255,0.03) !important;
  backdrop-filter: blur(6px) !important;
}

/* responsive tweaks */
@media (max-width: 720px) {
  .hero { flex-direction: column; align-items: flex-start; gap: 8px; }
  .hero .title { font-size: 1.4rem; }
  .big-cta { width: 100%; text-align: center; }
}
</style>
"""

# ------------------ System prompt & Groq key helper (unchanged logic) ------------------
SYSTEM_PROMPT = """
You are ProposaLLM, an expert academic and technical reviewer specializing in Data 
Science, ML, Systems Engineering and Research Methodology. Given a short thesis proposal 
or project summary, produce a structured JSON critique object that includes the following
fields (exact names required):

- novelty_score_out_of_5 (number, 1-5)
- novelty_assessment (string)
- feasibility_assessment (string)
- clarity_assessment (string)
- plagiarism_score_percent (number, integer percent)
- ai_content_probability (one of: "LOW","MEDIUM","HIGH" or a float probability)

If a field is not applicable, return a reasonable default (e.g., LOW for ai_content_probability).
Return ONLY a single JSON object. Do NOT wrap the object in markdown code fences.
"""

def get_groq_api_key_from_secrets_or_env() -> Union[str, None]:
    """
    Try several common placements in Streamlit secrets.toml and fallback to env var.
    """
    try:
        s = st.secrets
        if "GROQ_API_KEY" in s:
            return s["GROQ_API_KEY"]
        if "groq" in s and isinstance(s["groq"], dict) and "api_key" in s["groq"]:
            return s["groq"]["api_key"]
        if "GROQ" in s and isinstance(s["GROQ"], dict):
            if "GROQ_API_KEY" in s["GROQ"]:
                return s["GROQ"]["GROQ_API_KEY"]
            if "api_key" in s["GROQ"]:
                return s["GROQ"]["api_key"]
    except Exception:
        pass
    return os.environ.get("GROQ_API_KEY")

# Initialize Groq client (if key available)
api_key = get_groq_api_key_from_secrets_or_env()
groq_client = None
if api_key:
    try:
        groq_client = Groq(api_key=api_key)
    except TypeError:
        try:
            groq_client = Groq()
        except Exception:
            groq_client = None
    except Exception:
        groq_client = None
else:
    try:
        groq_client = Groq()
    except Exception:
        groq_client = None

# ------------------ Pydantic schema with tolerant coercions (unchanged) ------------------
class CritiqueOutput(BaseModel):
    novelty_score_out_of_5: int = Field(description="A score from 1 to 5 assessing originality.")
    novelty_assessment: str = Field(description="Detailed critique of novelty.")
    feasibility_assessment: str = Field(description="Detailed critique on feasibility.")
    clarity_assessment: str = Field(description="Detailed critique on clarity.")
    plagiarism_score_percent: Union[int, float] = Field(description="Simulated % similarity.")
    ai_content_probability: Union[str, float] = Field(description="Simulated AI prob as enum or float.",)

    @field_validator('novelty_score_out_of_5', mode='before')
    def coerce_novelty_score(cls, v):
        try:
            val = float(v)
        except Exception:
            raise ValueError("novelty_score_out_of_5 must be numeric or numeric string.")
        if val <= 5:
            mapped = int(round(val))
        else:
            if val <= 10:
                mapped = int(round((val / 10.0) * 5.0))
            elif val <= 100:
                mapped = int(round((val / 100.0) * 5.0))
            else:
                mapped = 5
        mapped = max(1, min(5, mapped))
        return mapped

    @field_validator('plagiarism_score_percent', mode='before')
    def convert_plagiarism_to_int(cls, v):
        try:
            val = float(v)
        except Exception:
            raise ValueError("plagiarism_score_percent must be numeric.")
        if val <= 1.0:
            val = val * 100.0
        return int(round(val))

    @field_validator('ai_content_probability', mode='before')
    def map_probability_to_enum(cls, v):
        if isinstance(v, str):
            ux = v.strip().upper()
            if ux in ("LOW","MEDIUM","HIGH"):
                return ux
        try:
            val = float(v)
        except Exception:
            raise ValueError("ai_content_probability must be numeric or one of LOW/MEDIUM/HIGH.")
        if 0 <= val <= 1:
            if val >= 0.75: return "HIGH"
            if val >= 0.30: return "MEDIUM"
            return "LOW"
        if 1 < val <= 100:
            p = val / 100.0
            if p >= 0.75: return "HIGH"
            if p >= 0.30: return "MEDIUM"
            return "LOW"
        return "LOW"

# ------------------ Normalization + run_analysis (unchanged logic) ------------------
def normalize_raw_output(raw_data: Any) -> Dict[str, Any]:
    if isinstance(raw_data, str):
        try:
            raw_data = json.loads(raw_data)
        except Exception:
            pass
    if isinstance(raw_data, dict) and len(raw_data) == 1:
        key = next(iter(raw_data))
        inner = raw_data[key]
        if isinstance(inner, dict):
            raw_data = inner
    out: Dict[str, Any] = {}
    if isinstance(raw_data, dict):
        if 'novelty_score_out_of_5' in raw_data:
            out['novelty_score_out_of_5'] = raw_data.get('novelty_score_out_of_5')
        elif 'novelty' in raw_data and isinstance(raw_data['novelty'], dict):
            nov = raw_data['novelty']
            if 'score' in nov:
                out['novelty_score_out_of_5'] = nov['score']
            if 'assessment' in nov:
                out['novelty_assessment'] = nov['assessment']
        elif 'novelty_score' in raw_data:
            out['novelty_score_out_of_5'] = raw_data['novelty_score']
        if 'novelty_assessment' in raw_data:
            out['novelty_assessment'] = raw_data['novelty_assessment']
        elif 'novelty_text' in raw_data:
            out['novelty_assessment'] = raw_data['novelty_text']
        if 'feasibility_assessment' in raw_data:
            out['feasibility_assessment'] = raw_data['feasibility_assessment']
        elif 'feasibility' in raw_data and isinstance(raw_data['feasibility'], dict):
            if 'assessment' in raw_data['feasibility']:
                out['feasibility_assessment'] = raw_data['feasibility']['assessment']
            elif 'text' in raw_data['feasibility']:
                out['feasibility_assessment'] = raw_data['feasibility']['text']
        if 'clarity_assessment' in raw_data:
            out['clarity_assessment'] = raw_data['clarity_assessment']
        elif 'clarity' in raw_data and isinstance(raw_data['clarity'], dict):
            if 'assessment' in raw_data['clarity']:
                out['clarity_assessment'] = raw_data['clarity']['assessment']
        if 'plagiarism_score_percent' in raw_data:
            out['plagiarism_score_percent'] = raw_data['plagiarism_score_percent']
        elif 'plagiarism' in raw_data:
            p = raw_data['plagiarism']
            if isinstance(p, dict) and 'score' in p:
                out['plagiarism_score_percent'] = p['score']
            else:
                out['plagiarism_score_percent'] = p
        if 'ai_content_probability' in raw_data:
            out['ai_content_probability'] = raw_data['ai_content_probability']
        elif 'ai_probability' in raw_data:
            out['ai_content_probability'] = raw_data['ai_probability']
        elif 'integrity' in raw_data and isinstance(raw_data['integrity'], dict):
            integrity = raw_data['integrity']
            if 'ai_probability' in integrity:
                out['ai_content_probability'] = integrity['ai_probability']
            elif 'ai_content_probability' in integrity:
                out['ai_content_probability'] = integrity['ai_content_probability']
    if 'novelty_score_out_of_5' not in out and isinstance(raw_data, dict):
        n = raw_data.get('novelty')
        if isinstance(n, str):
            import re
            m = re.search(r"score[:=]\s*([0-9]+(?:\.[0-9]+)?)", n, re.IGNORECASE)
            if m:
                out['novelty_score_out_of_5'] = float(m.group(1))
            if 'novelty_assessment' not in out:
                out['novelty_assessment'] = n
    return out

def run_analysis(proposal_text):
    st.session_state['analysis_complete'] = False
    if groq_client is None:
        st.error(
            "Groq client is not configured. Please add your API key to `.streamlit/secrets.toml` "
            "as `GROQ_API_KEY = \"...\"` or set the GROQ_API_KEY environment variable."
        )
        st.session_state['analysis_complete'] = False
        st.session_state['critique_data'] = None
        return False
    try:
        response = groq_client.chat.completions.create(
            model='llama-3.1-8b-instant',
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Analyze the following thesis proposal text:\\n\\n{proposal_text}"}
            ],
            response_format={"type": "json_object"},
            temperature=0.4
        )
        raw_json_text = response.choices[0].message.content
        st.session_state['_last_raw_llm_output'] = raw_json_text
        try:
            raw_data = json.loads(raw_json_text)
        except Exception:
            raw_data = raw_json_text
        normalized = normalize_raw_output(raw_data)
        data_to_validate = normalized if normalized else (raw_data if isinstance(raw_data, dict) else {})
        critique_output_object = CritiqueOutput.model_validate(data_to_validate)
        critique_json = critique_output_object.model_dump()
        if isinstance(critique_json['plagiarism_score_percent'], float):
            critique_json['plagiarism_score_percent'] = int(round(critique_json['plagiarism_score_percent']))
        st.session_state['critique_data'] = critique_json
        st.session_state['analysis_complete'] = True
        return True
    except ValidationError as e:
        raw = st.session_state.get('_last_raw_llm_output', '<no raw output captured>')
        try:
            preview = json.loads(raw) if isinstance(raw, str) else raw
            present_keys = list(preview.keys()) if isinstance(preview, dict) else None
        except Exception:
            present_keys = None
        st.error(
            "Analysis failed due to **JSON Schema Violation** (LLM Output Error). "
            "The model did not provide all required fields or the structure is corrupted.\\n\\n"
            f"Validation errors: {e}\\n\\n"
            f"Raw LLM output (for debugging):\\n{raw}\\n\\n"
            f"Top-level keys in LLM output (if any): {present_keys}\\n\\n"
            "I attempted to normalize nested structures (e.g., `novelty: {score, assessment}`) "
            "into the required flat schema. If the model is producing a new shape, copy the raw output above "
            "and I can add a mapping for it."
        )
        st.session_state['analysis_complete'] = False
        st.session_state['critique_data'] = None
        return False
    except Exception as e:
        st.error(f"Analysis failed: Could not connect to the Groq model or general error. Error: {e}")
        st.session_state['analysis_complete'] = False
        st.session_state['critique_data'] = None
        return False

# ------------------ UI rendering (maintains functionality + new visuals) ------------------
def render_ui():
    st.markdown(GLASS_CSS, unsafe_allow_html=True)

    # Floating bubbles markup (behind content)
    st.markdown("""
    <div id="bubbles" aria-hidden="true">
      <div class="bubble b1"></div>
      <div class="bubble b2"></div>
      <div class="bubble b3"></div>
      <div class="bubble b4"></div>
      <div class="bubble b5"></div>
    </div>
    """, unsafe_allow_html=True)

    # Header / hero (eye-catching glassmorphism)
    st.markdown("<div class='hero glass-card'><div style='flex:1'><h1 class='title'>ProposaLLM</h1><div class='subtitle'>Structured critiques for academic proposals — fast, clear, and honest.</div></div><div class='badge'>Prototype</div></div>", unsafe_allow_html=True)

    # Main input area
    with st.container():
        col1, col2 = st.columns([3,1])
        with col1:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.subheader("Paste your proposal or project summary")
            proposal_text = st.text_area("Proposal text", height=320, placeholder="Paste thesis or project summary here...")
            st.markdown("</div>", unsafe_allow_html=True)
        with col2:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.subheader("Options")
            expand_examples = st.checkbox("Use example proposal", value=False)
            if expand_examples:
                st.write("Example: A 12-page research thesis seeking to evaluate predictive maintenance for municipal assets using CCTV and IoT sensors in a mid-sized city in Botswana. Key deliverables: dataset curation, benchmark models, dashboard, and deployment guide.")
            st.markdown("</div>", unsafe_allow_html=True)

    if 'analysis_complete' not in st.session_state:
        st.session_state['analysis_complete'] = False
    if 'critique_data' not in st.session_state:
        st.session_state['critique_data'] = None

    # Render a large custom CTA (we still use Streamlit button to trigger)
    # We wrap the Streamlit button in HTML for visual, but rely on the real button for events.
    st.markdown("<div style='margin:14px 0; display:flex; gap:12px; align-items:center;'>", unsafe_allow_html=True)
    # Place a big visual CTA (non-functional) and the actual Streamlit button next to it
    st.markdown("<div style='flex:1'><button class='big-cta' onclick=''>Analyze proposal</button></div>", unsafe_allow_html=True)
    run_clicked = st.button("Run analysis", type="primary")  # this triggers the action
    st.markdown("</div>", unsafe_allow_html=True)

    if run_clicked:
        if not proposal_text:
            st.warning("Please paste a proposal first.")
        else:
            with st.spinner("Running ProposaLLM analysis..."):
                ok = run_analysis(proposal_text)
                if ok:
                    st.success("Analysis complete — see results below.")

    # Results display
    if st.session_state.get('critique_data'):
        data = st.session_state['critique_data']
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<div class='card-accent'></div>", unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:4px'>Quick metrics</h3>", unsafe_allow_html=True)
        st.markdown(f"""
        <div style='margin-top:8px'>
          <div class='kv'><b>Novelty</b> — {data['novelty_score_out_of_5']}/5</div>
          <div class='kv'><b>Plagiarism (sim)</b> — {data['plagiarism_score_percent']}%</div>
          <div class='kv'><b>AI content</b> — {data['ai_content_probability']}</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.subheader("Assessments")
        st.markdown("**Novelty assessment**")
        st.write(data['novelty_assessment'])
        st.markdown("**Feasibility assessment**")
        st.write(data['feasibility_assessment'])
        st.markdown("**Clarity assessment**")
        st.write(data['clarity_assessment'])
        st.markdown("</div>", unsafe_allow_html=True)

        # Raw LLM output for debugging (collapsible)
        with st.expander("Show raw LLM output (for debugging)"):
            st.code(st.session_state.get('_last_raw_llm_output','<none>'), language='json')

# ------------------ Run ------------------
if __name__ == "__main__":
    render_ui()
