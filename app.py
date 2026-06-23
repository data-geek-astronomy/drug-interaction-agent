import gradio as gr
import json

# ── Pre-computed demo scenarios ──────────────────────────────────────────────

DEMO_SCENARIOS = [
    {
        "patient": "Margaret Holloway",
        "age": 72,
        "new_drug": "Aspirin 325 mg",
        "current_meds": "Warfarin 5 mg daily",
        "conditions": "Atrial fibrillation, hypertension",
        "overall_risk": "CRITICAL",
        "prescription_decision": "DO NOT PRESCRIBE — Seek alternative",
        "clinical_reasoning": (
            "Warfarin is a vitamin K antagonist anticoagulant with a narrow therapeutic index. "
            "Aspirin irreversibly inhibits platelet COX-1, impairing platelet aggregation, and "
            "also displaces warfarin from plasma proteins, elevating free warfarin levels. "
            "The combined anticoagulant + antiplatelet effect dramatically increases the risk of "
            "serious or fatal hemorrhage, including intracranial, GI, and soft-tissue bleeds. "
            "This combination should be avoided unless explicitly indicated (e.g., mechanical heart valve) "
            "with close INR surveillance and PPI cover."
        ),
        "interactions": [
            "Warfarin + Aspirin → additive bleeding risk (pharmacodynamic synergy)",
            "Aspirin displaces warfarin from albumin → elevated free warfarin → supratherapeutic INR",
            "Aspirin-induced GI mucosal damage compounds hemorrhagic risk",
        ],
        "alternatives": ["Acetaminophen 500 mg PRN for analgesia", "Clopidogrel (only if dual therapy is intentional)", "Topical NSAIDs for localised pain"],
        "monitoring": ["INR within 3 days of any NSAID introduction", "Stool occult blood monthly", "Signs of bleeding: bruising, haematuria, melaena"],
    },
    {
        "patient": "Carlos Mendes",
        "age": 58,
        "new_drug": "IV Iodinated Contrast (Omnipaque)",
        "current_meds": "Metformin 1000 mg twice daily",
        "conditions": "Type 2 diabetes, CKD stage 3a",
        "overall_risk": "HIGH",
        "prescription_decision": "HOLD — Withhold metformin 48 h before and after contrast",
        "clinical_reasoning": (
            "Iodinated contrast agents can cause acute contrast-induced nephropathy (CIN), transiently "
            "reducing GFR. Metformin is renally cleared; if GFR drops, metformin accumulates and inhibits "
            "hepatic lactate metabolism, precipitating life-threatening lactic acidosis (mortality ~50%). "
            "Current CKD stage 3a (eGFR 45-59) already places this patient at elevated baseline risk. "
            "The ACR and ESUR guidelines mandate metformin cessation at the time of contrast administration "
            "and 48-hour withholding post-procedure with renal function reassessment before resuming."
        ),
        "interactions": [
            "Contrast → CIN → reduced metformin clearance → metformin accumulation",
            "Metformin accumulation → inhibition of hepatic gluconeogenesis and lactate oxidation → lactic acidosis",
            "Existing CKD 3a amplifies risk of contrast-induced eGFR decline",
        ],
        "alternatives": ["Hold metformin 48 h; use insulin sliding scale intra-procedure", "Ensure hydration with IV normal saline before contrast", "Use low-osmolar or iso-osmolar contrast agent"],
        "monitoring": ["Serum creatinine / eGFR at 48 h post-contrast", "Lactate if patient develops nausea, vomiting, or dyspnoea", "Blood glucose during metformin hold"],
    },
    {
        "patient": "Susan Park",
        "age": 65,
        "new_drug": "Potassium Chloride 20 mEq supplement",
        "current_meds": "Lisinopril 10 mg daily, Spironolactone 25 mg daily",
        "conditions": "Heart failure (HFrEF), CKD stage 2",
        "overall_risk": "MODERATE",
        "prescription_decision": "PRESCRIBE WITH CAUTION — Reduce dose; monitor potassium closely",
        "clinical_reasoning": (
            "Lisinopril (ACE inhibitor) and spironolactone (aldosterone antagonist) both independently "
            "raise serum potassium by reducing renal potassium excretion. Adding exogenous KCl supplementation "
            "creates a triple-threat hyperkalaemia risk. Hyperkalaemia (K+ >5.5 mEq/L) can trigger fatal "
            "cardiac arrhythmias. The patient's CKD stage 2 further impairs potassium homeostasis. "
            "If KCl is clinically necessary (documented hypokalaemia), the dose should be halved and "
            "electrolytes reassessed within 1 week."
        ),
        "interactions": [
            "Lisinopril → reduced aldosterone → decreased renal K+ excretion",
            "Spironolactone → direct aldosterone antagonism → further K+ retention",
            "Additive hyperkalaemic effect with exogenous KCl supplementation",
            "CKD stage 2 reduces buffering capacity for K+ fluctuations",
        ],
        "alternatives": ["Dietary potassium restriction if mild hypokalaemia", "Lower KCl dose: 10 mEq daily with weekly labs", "Consider dietary review before pharmacological replacement"],
        "monitoring": ["Serum K+ at baseline, day 7, day 14", "ECG if K+ >5.5 mEq/L", "Renal function panel every 2 weeks during initiation"],
    },
    {
        "patient": "Priya Nair",
        "age": 28,
        "new_drug": "Amoxicillin 500 mg TID × 7 days",
        "current_meds": "Ethinyl estradiol / Levonorgestrel OCP (Microgynon)",
        "conditions": "Recurrent UTI, no other conditions",
        "overall_risk": "LOW",
        "prescription_decision": "PRESCRIBE — Counsel on additional contraception",
        "clinical_reasoning": (
            "The historical concern that broad-spectrum antibiotics reduce OCP efficacy via gut flora "
            "disruption and enterohepatic recirculation of oestrogens has not been confirmed in controlled "
            "trials for most antibiotics, including amoxicillin. However, rifampicin (a CYP3A4 inducer) "
            "is a notable exception. Current FSRH guidance considers the interaction unproven for most "
            "antibiotics, but as a precaution patients should be advised to use barrier contraception "
            "during the antibiotic course and for 7 days after completion. No dose adjustment required."
        ),
        "interactions": [
            "Theoretical: amoxicillin may alter gut flora → reduced oestrogen re-absorption via enterohepatic circulation",
            "Evidence level: LOW — not confirmed in RCTs for amoxicillin",
            "No CYP enzyme induction/inhibition involved",
        ],
        "alternatives": ["Nitrofurantoin (preferred UTI agent in premenopausal women with normal renal function)", "Trimethoprim (if local sensitivities permit)"],
        "monitoring": ["No routine lab monitoring required", "Advise barrier contraception for duration of course + 7 days", "Return if UTI symptoms persist beyond 48 h"],
    },
    {
        "patient": "James Whitfield",
        "age": 54,
        "new_drug": "Atorvastatin 20 mg at night",
        "current_meds": "None",
        "conditions": "Primary hypercholesterolaemia, no other medications",
        "overall_risk": "CLEAR",
        "prescription_decision": "PRESCRIBE — No interactions identified",
        "clinical_reasoning": (
            "Atorvastatin as monotherapy in a patient with no concurrent medications presents no "
            "drug-drug interaction risk. Atorvastatin is metabolised by CYP3A4; in the absence of "
            "CYP3A4 inhibitors (e.g., macrolides, azole antifungals, ciclosporin) or inducers (e.g., "
            "rifampicin), pharmacokinetic interactions are not expected. The patient should be counselled "
            "on avoiding large quantities of grapefruit juice (CYP3A4 inhibition) and reporting any "
            "unexplained muscle pain or weakness (myopathy / rhabdomyolysis screening)."
        ),
        "interactions": ["No current drug-drug interactions identified", "Theoretical: future CYP3A4 inhibitor co-prescribing would require statin dose review"],
        "alternatives": ["N/A — atorvastatin is an appropriate first-line choice"],
        "monitoring": ["LFTs at baseline and 3 months", "Lipid panel at 6-8 weeks for efficacy", "CK only if myalgia symptoms develop"],
    },
]

RISK_STYLES = {
    "CRITICAL": ("rgba(220,38,38,0.25)", "#fca5a5", "#dc2626", "🚨"),
    "HIGH":     ("rgba(194,65,12,0.25)", "#fdba74", "#ea580c", "⚠️"),
    "MODERATE": ("rgba(161,98,7,0.25)",  "#fde047", "#ca8a04", "⚡"),
    "LOW":      ("rgba(21,128,61,0.25)", "#86efac", "#16a34a", "✅"),
    "CLEAR":    ("rgba(37,99,235,0.25)", "#93c5fd", "#2563eb", "💚"),
}


def build_drug_card(s: dict) -> str:
    risk = s["overall_risk"]
    bg, text_color, border_color, icon = RISK_STYLES[risk]

    interactions_html = "".join(
        f'<li style="color:#e2e8f0;margin-bottom:4px;">{i}</li>'
        for i in s["interactions"]
    )
    alternatives_html = "".join(
        f'<li style="color:#e2e8f0;margin-bottom:4px;">{a}</li>'
        for a in s["alternatives"]
    )
    monitoring_html = "".join(
        f'<li style="color:#e2e8f0;margin-bottom:4px;">{m}</li>'
        for m in s["monitoring"]
    )

    return f"""
<div style="background:rgba(15,23,42,0.85);border:1px solid rgba(148,163,184,0.2);
            border-radius:16px;padding:24px;margin-bottom:20px;font-family:system-ui,sans-serif;">

  <!-- Header row -->
  <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;margin-bottom:18px;">
    <div>
      <div style="color:#94a3b8;font-size:12px;text-transform:uppercase;letter-spacing:1px;">Patient</div>
      <div style="color:#f1f5f9;font-size:20px;font-weight:700;">{s['patient']}</div>
      <div style="color:#94a3b8;font-size:13px;">Age {s['age']} · New drug: <span style="color:#e2e8f0;">{s['new_drug']}</span></div>
    </div>
    <div style="background:{bg};border:2px solid {border_color};border-radius:12px;
                padding:10px 20px;text-align:center;">
      <div style="color:{text_color};font-size:24px;font-weight:800;line-height:1;">{icon} {risk}</div>
      <div style="color:{text_color};font-size:11px;margin-top:2px;">INTERACTION RISK</div>
    </div>
  </div>

  <!-- Current meds -->
  <div style="background:rgba(51,65,85,0.5);border-radius:8px;padding:12px;margin-bottom:14px;">
    <span style="color:#94a3b8;font-size:12px;text-transform:uppercase;">Current Medications · </span>
    <span style="color:#e2e8f0;">{s['current_meds']}</span>
  </div>

  <!-- Decision banner -->
  <div style="background:{bg};border-left:4px solid {border_color};border-radius:0 8px 8px 0;
              padding:12px 16px;margin-bottom:14px;">
    <div style="color:#94a3b8;font-size:11px;text-transform:uppercase;margin-bottom:2px;">Prescription Decision</div>
    <div style="color:{text_color};font-size:15px;font-weight:600;">{s['prescription_decision']}</div>
  </div>

  <!-- Clinical reasoning -->
  <div style="margin-bottom:16px;">
    <div style="color:#7dd3fc;font-size:13px;font-weight:600;margin-bottom:6px;">Clinical Reasoning</div>
    <div style="color:#cbd5e1;font-size:14px;line-height:1.6;">{s['clinical_reasoning']}</div>
  </div>

  <!-- Three columns -->
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;">
    <div style="background:rgba(51,65,85,0.4);border-radius:10px;padding:14px;">
      <div style="color:#f87171;font-size:12px;font-weight:600;margin-bottom:8px;">⚗️ Specific Interactions</div>
      <ul style="margin:0;padding-left:18px;">{interactions_html}</ul>
    </div>
    <div style="background:rgba(51,65,85,0.4);border-radius:10px;padding:14px;">
      <div style="color:#86efac;font-size:12px;font-weight:600;margin-bottom:8px;">💊 Alternative Medications</div>
      <ul style="margin:0;padding-left:18px;">{alternatives_html}</ul>
    </div>
    <div style="background:rgba(51,65,85,0.4);border-radius:10px;padding:14px;">
      <div style="color:#fde047;font-size:12px;font-weight:600;margin-bottom:8px;">📊 Monitoring Parameters</div>
      <ul style="margin:0;padding-left:18px;">{monitoring_html}</ul>
    </div>
  </div>
</div>
"""


def render_all_demos():
    return "".join(build_drug_card(s) for s in DEMO_SCENARIOS)


def run_live_analysis(patient_name, age, new_drug, dose, current_meds, conditions, allergies, weight_kg, api_key):
    if not api_key or not api_key.strip():
        return '<div style="color:#f87171;padding:20px;background:rgba(220,38,38,0.15);border-radius:10px;">Please enter your OpenAI API key.</div>'
    if not new_drug or not new_drug.strip():
        return '<div style="color:#fde047;padding:20px;background:rgba(161,98,7,0.15);border-radius:10px;">Please enter the new drug name.</div>'

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key.strip())

        prompt = f"""You are a clinical pharmacist AI. Perform a comprehensive drug-drug interaction safety screen.

Patient: {patient_name}, Age: {age}, Weight: {weight_kg} kg
New Drug + Dose: {new_drug} {dose}
Current Medications: {current_meds or 'None'}
Medical Conditions: {conditions or 'None'}
Allergies: {allergies or 'None'}

Return a JSON object with these exact keys:
- overall_risk: one of CRITICAL, HIGH, MODERATE, LOW, CLEAR
- prescription_decision: short action statement
- clinical_reasoning: 3-4 sentence explanation
- specific_interactions: list of strings (each interaction mechanism)
- alternative_medications: list of strings
- monitoring_parameters: list of strings

Return ONLY valid JSON. No markdown fences."""

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=900,
        )
        raw = response.choices[0].message.content.strip()
        # Strip possible markdown fences
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        data = json.loads(raw)

        scenario = {
            "patient": patient_name or "Patient",
            "age": age,
            "new_drug": f"{new_drug} {dose}".strip(),
            "current_meds": current_meds or "None",
            "conditions": conditions or "None",
            "overall_risk": data.get("overall_risk", "MODERATE"),
            "prescription_decision": data.get("prescription_decision", "Review required"),
            "clinical_reasoning": data.get("clinical_reasoning", ""),
            "interactions": data.get("specific_interactions", []),
            "alternatives": data.get("alternative_medications", []),
            "monitoring": data.get("monitoring_parameters", []),
        }
        return build_drug_card(scenario)

    except json.JSONDecodeError as e:
        return f'<div style="color:#f87171;padding:20px;background:rgba(220,38,38,0.15);border-radius:10px;">JSON parse error: {str(e)}<br>Raw response may have been malformed.</div>'
    except Exception as e:
        return f'<div style="color:#f87171;padding:20px;background:rgba(220,38,38,0.15);border-radius:10px;">Error: {str(e)}</div>'


HOW_IT_WORKS_HTML = """
<div style="font-family:system-ui,sans-serif;color:#e2e8f0;padding:8px;">
  <h2 style="color:#f8fafc;font-size:22px;margin-bottom:6px;">How the Drug Interaction Agent Works</h2>
  <p style="color:#94a3b8;margin-bottom:24px;">A multi-step n8n automation workflow + GPT-4 clinical reasoning engine.</p>

  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin-bottom:24px;">
    <div style="background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.35);border-radius:12px;padding:16px;">
      <div style="font-size:28px;margin-bottom:8px;">1️⃣</div>
      <div style="color:#fca5a5;font-weight:600;margin-bottom:6px;">Input Collection</div>
      <div style="color:#cbd5e1;font-size:13px;">Patient demographics, new drug with dose, full medication list, conditions, allergies, and weight are captured via the Gradio UI.</div>
    </div>
    <div style="background:rgba(251,146,60,0.15);border:1px solid rgba(251,146,60,0.35);border-radius:12px;padding:16px;">
      <div style="font-size:28px;margin-bottom:8px;">2️⃣</div>
      <div style="color:#fdba74;font-weight:600;margin-bottom:6px;">n8n Workflow Trigger</div>
      <div style="color:#cbd5e1;font-size:13px;">The payload is sent to an n8n webhook which orchestrates the analysis pipeline — validating inputs and enriching the context.</div>
    </div>
    <div style="background:rgba(99,102,241,0.15);border:1px solid rgba(99,102,241,0.35);border-radius:12px;padding:16px;">
      <div style="font-size:28px;margin-bottom:8px;">3️⃣</div>
      <div style="color:#a5b4fc;font-weight:600;margin-bottom:6px;">GPT-4 Safety Analysis</div>
      <div style="color:#cbd5e1;font-size:13px;">A structured clinical pharmacology prompt extracts risk level, interaction mechanisms, alternatives, and monitoring parameters as structured JSON.</div>
    </div>
    <div style="background:rgba(16,185,129,0.15);border:1px solid rgba(16,185,129,0.35);border-radius:12px;padding:16px;">
      <div style="font-size:28px;margin-bottom:8px;">4️⃣</div>
      <div style="color:#6ee7b7;font-weight:600;margin-bottom:6px;">Risk Classification</div>
      <div style="color:#cbd5e1;font-size:13px;">Results are classified into CRITICAL / HIGH / MODERATE / LOW / CLEAR tiers with colour-coded prescription decision output.</div>
    </div>
  </div>

  <div style="background:rgba(51,65,85,0.5);border-radius:12px;padding:16px;margin-bottom:16px;">
    <div style="color:#7dd3fc;font-weight:600;margin-bottom:8px;">⚠️ Clinical Disclaimer</div>
    <div style="color:#94a3b8;font-size:13px;line-height:1.6;">
      This tool is intended for <strong style="color:#e2e8f0;">educational and research purposes only</strong>.
      It does not constitute medical advice and should not replace the clinical judgement of a licensed pharmacist or physician.
      Always verify interactions using authoritative references (BNF, Micromedex, Lexicomp) before making prescribing decisions.
    </div>
  </div>

  <div style="background:rgba(51,65,85,0.5);border-radius:12px;padding:16px;">
    <div style="color:#7dd3fc;font-weight:600;margin-bottom:8px;">🔗 n8n Automation Workflow</div>
    <div style="color:#94a3b8;font-size:13px;">
      View the underlying n8n workflow:
      <a href="https://aravind5.app.n8n.cloud/workflow/PLACEHOLDER_DRUG" target="_blank"
         style="color:#7dd3fc;">https://aravind5.app.n8n.cloud/workflow/PLACEHOLDER_DRUG</a>
    </div>
  </div>
</div>
"""

# ── Gradio App ────────────────────────────────────────────────────────────────

with gr.Blocks(theme=gr.themes.Soft(), title="Drug-Drug Interaction Safety Screener") as demo:
    gr.HTML("""
    <div style="text-align:center;padding:24px 16px 8px;font-family:system-ui,sans-serif;">
      <div style="font-size:48px;margin-bottom:8px;">💊</div>
      <h1 style="color:#f1f5f9;font-size:28px;font-weight:800;margin:0 0 6px;">Drug-Drug Interaction Safety Screener</h1>
      <p style="color:#94a3b8;font-size:15px;max-width:600px;margin:0 auto;">
        AI-powered clinical pharmacology agent — screens medication combinations for dangerous interactions
        and provides evidence-based prescribing guidance.
      </p>
    </div>
    """)

    with gr.Tabs():

        # ── Tab 1: Live Demo ──────────────────────────────────────────────────
        with gr.Tab("🔬 Live Demo"):
            gr.HTML("""
            <div style="background:rgba(37,99,235,0.15);border:1px solid rgba(37,99,235,0.35);
                        border-radius:10px;padding:12px 16px;margin-bottom:16px;font-family:system-ui,sans-serif;">
              <span style="color:#93c5fd;font-weight:600;">5 pre-computed scenarios</span>
              <span style="color:#cbd5e1;"> — no API key required. Covers CRITICAL → CLEAR risk levels.</span>
            </div>
            """)
            demo_output = gr.HTML(value=render_all_demos())

        # ── Tab 2: Live Analysis ──────────────────────────────────────────────
        with gr.Tab("⚡ Live Analysis"):
            gr.HTML("""
            <div style="background:rgba(161,98,7,0.15);border:1px solid rgba(161,98,7,0.35);
                        border-radius:10px;padding:12px 16px;margin-bottom:16px;font-family:system-ui,sans-serif;">
              <span style="color:#fde047;font-weight:600;">Live GPT-4 analysis</span>
              <span style="color:#cbd5e1;"> — enter your own patient data and OpenAI API key.</span>
            </div>
            """)
            with gr.Row():
                with gr.Column(scale=1):
                    patient_name = gr.Textbox(label="Patient Name", placeholder="e.g. Jane Smith")
                    age = gr.Slider(minimum=18, maximum=90, value=50, step=1, label="Age")
                    weight_kg = gr.Slider(minimum=40, maximum=150, value=70, step=1, label="Weight (kg)")
                    new_drug = gr.Textbox(label="New Drug Name", placeholder="e.g. Warfarin")
                    dose = gr.Textbox(label="Dose & Frequency", placeholder="e.g. 5 mg once daily")
                    current_meds = gr.Textbox(
                        label="Current Medications (comma-separated)",
                        placeholder="e.g. Aspirin 75mg, Metoprolol 50mg",
                        lines=3,
                    )
                    conditions = gr.Textbox(
                        label="Medical Conditions",
                        placeholder="e.g. Atrial fibrillation, Type 2 diabetes",
                        lines=2,
                    )
                    allergies = gr.Textbox(label="Allergies", placeholder="e.g. Penicillin, Sulfa drugs")
                    api_key = gr.Textbox(type="password", label="OpenAI API Key", placeholder="sk-...")
                    submit_btn = gr.Button("🔍 Screen for Interactions", variant="primary")

                with gr.Column(scale=2):
                    live_output = gr.HTML(value='<div style="color:#94a3b8;padding:40px;text-align:center;font-family:system-ui,sans-serif;">Analysis results will appear here.</div>')

            submit_btn.click(
                fn=run_live_analysis,
                inputs=[patient_name, age, new_drug, dose, current_meds, conditions, allergies, weight_kg, api_key],
                outputs=live_output,
            )

        # ── Tab 3: How It Works ───────────────────────────────────────────────
        with gr.Tab("ℹ️ How It Works"):
            gr.HTML(HOW_IT_WORKS_HTML)

if __name__ == "__main__":
    demo.launch()
