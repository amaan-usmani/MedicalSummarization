/* ═══════════════════════════════════════════════════════════════
   MedSummarize AI — Frontend Logic
   ═══════════════════════════════════════════════════════════════ */

const API = "";  // Same origin — Flask serves both

// ── Sample medical texts ───────────────────────────────────────
const SAMPLES = [
  {
    title: "Acute MI",
    text: "Patient is a 45-year-old male presenting with severe chest pain and shortness of breath. He has a history of hypertension and Type 2 diabetes. ECG shows ST-segment elevation indicative of an acute myocardial infarction. Patient was administered aspirin and nitroglycerin. Plan is to transfer to the cath lab immediately for angiography."
  },
  {
    title: "Pneumonia",
    text: "A 62-year-old female presents with a 5-day history of productive cough with yellow-green sputum, fever of 39.2°C, and pleuritic chest pain on the right side. Chest X-ray reveals right lower lobe consolidation. White blood cell count is elevated at 15,200/μL. Blood cultures were drawn and empiric antibiotic therapy with ceftriaxone and azithromycin was initiated."
  },
  {
    title: "Chronic Kidney Disease",
    text: "Patient is a 58-year-old male with a history of long-standing hypertension and Type 2 diabetes mellitus. Lab results show serum creatinine of 3.2 mg/dL and eGFR of 22 mL/min/1.73m², consistent with Stage 4 chronic kidney disease. Urinalysis shows proteinuria. Patient was started on ACE inhibitor therapy and referred to nephrology."
  },
  {
    title: "Stroke",
    text: "A 71-year-old right-handed male was brought to the emergency department with acute onset of left-sided weakness and slurred speech approximately 2 hours ago. CT head without contrast shows no hemorrhage. CT angiography reveals occlusion of the right middle cerebral artery. NIHSS score is 14. IV alteplase was administered."
  },
  {
    title: "Post-Surgical",
    text: "Patient is a 34-year-old female presenting for follow-up 2 weeks after laparoscopic cholecystectomy for acute calculous cholecystitis. She reports mild residual pain at the umbilical port site but no fever, nausea, or vomiting. Surgical wounds are clean, dry, and intact. Pathology confirmed chronic cholecystitis with cholelithiasis."
  }
];

// Entity type color classes
const ENTITY_COLORS = {
  DISEASE: "entity-DISEASE", SYMPTOM: "entity-SYMPTOM",
  DRUG: "entity-DRUG", PROCEDURE: "entity-PROCEDURE",
  ANATOMY: "entity-ANATOMY", LAB_VALUE: "entity-LAB_VALUE",
  DOSAGE: "entity-DOSAGE", SEVERITY: "entity-SEVERITY",
  AGE: "entity-AGE", DESCRIPTION: "entity-default",
  EVENT: "entity-default", SEX: "entity-default",
  DATE: "entity-default", DURATION: "entity-default",
  FREQUENCY: "entity-default", HISTORY: "entity-default",
  OUTCOME: "entity-default", LOCATION: "entity-default"
};

const ENTITY_ICONS = {
  DISEASE: "🦠", SYMPTOM: "🤒", DRUG: "💊", PROCEDURE: "🔬",
  ANATOMY: "🫁", LAB_VALUE: "🧪", DOSAGE: "💉", SEVERITY: "⚠️",
  AGE: "📅", DESCRIPTION: "📝", EVENT: "📋", SEX: "👤",
  DATE: "🗓️", DURATION: "⏱️", FREQUENCY: "🔄", HISTORY: "📜",
  OUTCOME: "✅", LOCATION: "📍"
};

// ── Initialization ─────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  initSampleChips();
});

// ── Sample Chips ───────────────────────────────────────────────
function initSampleChips() {
  ["pipeline"].forEach(section => {
    const container = document.getElementById(`sample-chips-${section}`);
    if (!container) return;
    SAMPLES.forEach((s, i) => {
      const chip = document.createElement("button");
      chip.className = "chip";
      chip.textContent = s.title;
      chip.onclick = () => {
        document.getElementById(`${section}-input`).value = s.text;
      };
      container.appendChild(chip);
    });
  });
}



// ── Loading HTML ───────────────────────────────────────────────
function showLoading(containerId, message) {
  document.getElementById(containerId).innerHTML = `
    <div class="result-panel">
      <div class="loading-overlay">
        <div class="pulse-ring"></div>
        <p>${message}</p>
        <p style="font-size:0.78rem; color:var(--text-muted);">Please wait while we process the report...</p>
      </div>
    </div>
  `;
}

function showError(containerId, error) {
  document.getElementById(containerId).innerHTML = `
    <div class="result-panel" style="border-color:rgba(247,37,133,0.3);">
      <h3 style="color:var(--accent-pink);">⚠️ Error</h3>
      <p class="result-text" style="color:var(--accent-pink);">${error}</p>
    </div>
  `;
}

// ── API Calls ──────────────────────────────────────────────────

async function runPipeline() {
  const text = document.getElementById("pipeline-input").value.trim();
  if (!text) return alert("Please enter or select a medical text.");

  const btn = document.getElementById("btn-run-pipeline");
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span> Processing...';
  showLoading("pipeline-results", "Analyzing report...");

  try {
    const res = await fetch(`${API}/api/pipeline`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });
    const data = await res.json();
    if (data.error) throw new Error(data.error);
    renderPipelineResults(data);
  } catch (e) {
    showError("pipeline-results", e.message);
  } finally {
    btn.disabled = false;
    btn.innerHTML = '<svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor"><polygon points="4,2 14,8 4,14"/></svg> Analyze Report';
  }
}

// ── File Upload ────────────────────────────────────────────────

async function handleFileUpload(event) {
  const file = event.target.files[0];
  if (!file) return;
  
  document.getElementById("file-upload-name").textContent = "Selected: " + file.name;
  
  const btn = document.getElementById("btn-run-pipeline");
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span> Processing File...';
  showLoading("pipeline-results", "Analyzing document...");
  
  const formData = new FormData();
  formData.append("file", file);
  
  try {
    const res = await fetch(`${API}/api/upload`, {
      method: "POST",
      body: formData
    });
    const data = await res.json();
    if (data.error) throw new Error(data.error);
    
    // Update the textarea with the extracted text
    if (data.original) {
        document.getElementById("pipeline-input").value = data.original;
    }
    
    renderPipelineResults(data);
  } catch (e) {
    showError("pipeline-results", e.message);
  } finally {
    btn.disabled = false;
    btn.innerHTML = '<svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor"><polygon points="4,2 14,8 4,14"/></svg> Analyze Report';
    event.target.value = '';
  }
}

// ── Rendering ──────────────────────────────────────────────────

function renderPipelineResults(data) {
  const container = document.getElementById("pipeline-results");

  let html = `
    <div class="result-panel" style="position: relative; overflow: hidden; padding: 32px; background: rgba(15, 25, 55, 0.6); border: 1px solid rgba(0, 212, 170, 0.3); box-shadow: 0 8px 32px rgba(0, 212, 170, 0.1);">
      <div style="position: absolute; top: -30px; left: -30px; width: 150px; height: 150px; background: radial-gradient(circle, rgba(0,212,170,0.15) 0%, transparent 70%); border-radius: 50%;"></div>
      <h3 style="font-size: 1.2rem; color: #fff; margin-bottom: 16px; display: flex; align-items: center; gap: 12px; letter-spacing: 0.05em;">
        <span style="font-size: 1.6rem;">✨</span> AI Generated Summary
      </h3>
      <div class="result-text" style="font-size: 1.05rem; line-height: 1.85; color: #e8ecf4; font-weight: 400; padding: 24px; background: rgba(0,0,0,0.3); border-radius: 12px; border-left: 4px solid var(--accent-teal);">
        ${escapeHtml(data.summary)}
      </div>
    </div>
  `;

  if (data.insights) {
    const riskColor = data.insights.risk_level === 'HIGH' ? '#ff4d4d' : 
                     (data.insights.risk_level === 'MEDIUM' ? '#ffa64d' : '#4dff88');
    const riskShadow = data.insights.risk_level === 'HIGH' ? 'rgba(255, 77, 77, 0.2)' : 
                      (data.insights.risk_level === 'MEDIUM' ? 'rgba(255, 166, 77, 0.2)' : 'rgba(77, 255, 136, 0.2)');

    html += `
      <div class="result-panel" style="margin-top: 24px; padding: 32px; background: rgba(15, 25, 55, 0.4);">
        <h3 style="font-size: 1.2rem; color: #fff; margin-bottom: 24px; display: flex; align-items: center; gap: 12px; letter-spacing: 0.05em;">
          <span style="font-size: 1.6rem;">🏥</span> Clinical Insights Dashboard
        </h3>
        
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px;">
          
          <!-- Risk Level Card -->
          <div style="background: rgba(0,0,0,0.25); border: 1px solid ${riskColor}40; border-radius: 16px; padding: 24px; position: relative; overflow: hidden; box-shadow: 0 4px 20px ${riskShadow};">
            <div style="position: absolute; top: 0; left: 0; width: 100%; height: 5px; background: ${riskColor};"></div>
            <div style="font-size: 0.85rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.08em; font-weight: 700; margin-bottom: 12px;">Risk Level</div>
            <div style="font-size: 2.2rem; font-weight: 800; color: ${riskColor}; letter-spacing: 0.02em; text-shadow: 0 2px 10px ${riskShadow};">${data.insights.risk_level}</div>
          </div>

          <!-- Recommended Action Card -->
          <div style="background: rgba(0,0,0,0.25); border: 1px solid rgba(0,180,216,0.25); border-radius: 16px; padding: 24px; grid-column: 1 / -1;">
            <div style="font-size: 0.85rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.08em; font-weight: 700; margin-bottom: 16px; display: flex; align-items: center; gap: 8px;">
              <span style="color: var(--accent-cyan);">⚡</span> Recommended Actions
            </div>
            <ul style="margin: 0; padding-left: 20px; color: #e8ecf4; font-weight: 500; font-size: 1.05rem; line-height: 1.7;">
              ${data.insights.recommended_action.map(a => `<li style="margin-bottom: 8px;">${escapeHtml(a)}</li>`).join('')}
            </ul>
          </div>

          <!-- Diseases Card -->
          <div style="background: rgba(0,0,0,0.25); border: 1px solid rgba(247,37,133,0.25); border-radius: 16px; padding: 24px;">
            <div style="font-size: 0.85rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.08em; font-weight: 700; margin-bottom: 16px;">🦠 Diseases Detected</div>
            <div style="display: flex; flex-wrap: wrap; gap: 10px;">
              ${data.insights.diseases.length > 0 ? data.insights.diseases.map(d => `<span style="background: rgba(247,37,133,0.15); border: 1px solid rgba(247,37,133,0.3); color: #ff85c0; padding: 6px 14px; border-radius: 8px; font-size: 0.9rem; font-weight: 600;">${escapeHtml(d)}</span>`).join('') : '<span style="color: var(--text-muted); font-style: italic;">None detected</span>'}
            </div>
          </div>
          
          <!-- Medications Card -->
          <div style="background: rgba(0,0,0,0.25); border: 1px solid rgba(0,212,170,0.25); border-radius: 16px; padding: 24px;">
            <div style="font-size: 0.85rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.08em; font-weight: 700; margin-bottom: 16px;">💊 Medications</div>
            <div style="display: flex; flex-wrap: wrap; gap: 10px;">
              ${data.insights.medications.length > 0 ? data.insights.medications.map(m => `<span style="background: rgba(0,212,170,0.15); border: 1px solid rgba(0,212,170,0.3); color: #5ce6c4; padding: 6px 14px; border-radius: 8px; font-size: 0.9rem; font-weight: 600;">${escapeHtml(m)}</span>`).join('') : '<span style="color: var(--text-muted); font-style: italic;">None detected</span>'}
            </div>
          </div>
          
        </div>
      </div>
    `;
  }

  if (data.entities && Object.keys(data.entities).length > 0) {
    html += `<div class="result-panel" style="margin-top: 24px; padding: 32px;"><h3 style="font-size: 1.1rem; margin-bottom: 20px;">🏷️ Detailed Entity Breakdown</h3>`;
    html += renderEntityTags(data.entities);
    html += `</div>`;
  }

  if (data.attention_map && data.attention_map.length > 0) {
    let attentionHtml = data.attention_map.map(token => {
      if (token.weight === 0.0 && token.text.trim() === "") return token.text;
      
      let opacity = 0;
      let color = "rgba(0, 212, 170, 0)";
      
      if (token.weight > 0.6) {
        opacity = (token.weight - 0.5) * 2;
        color = `rgba(247, 37, 133, ${opacity * 0.4})`;
      } else if (token.weight > 0.1) {
        opacity = token.weight;
        color = `rgba(0, 212, 170, ${opacity * 0.5})`;
      }
      
      let style = `background-color: ${color}; border-radius: 4px; padding: 2px 4px; margin: 0 1px; transition: background-color 0.2s ease; cursor: default;`;
      if (token.weight > 0.6) {
        style += " font-weight: 700; color: #ffb3d9;";
      } else if (token.weight > 0.1) {
        style += " font-weight: 600; color: #80ffd4;";
      }
      
      return `<span style="${style}" title="Weight: ${token.weight.toFixed(2)}" onmouseover="this.style.filter='brightness(1.2)'" onmouseout="this.style.filter='none'">${escapeHtml(token.text)}</span>`;
    }).join('');

    html += `
      <div class="result-panel" style="margin-top: 24px; padding: 32px; background: rgba(10, 14, 26, 0.8);">
        <h3 style="font-size: 1.1rem; display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
          <span style="font-size: 1.4rem;">🔍</span> AI Attention Visualization
        </h3>
        <p style="font-size: 0.85rem; color: var(--text-muted); margin-bottom: 20px; display: flex; gap: 16px; align-items: center;">
          <span><span style="display:inline-block; width:12px; height:12px; background:rgba(247,37,133,0.4); border-radius:3px; margin-right:6px;"></span> <strong style="color:#ff85c0;">Entity Trigger</strong></span>
          <span><span style="display:inline-block; width:12px; height:12px; background:rgba(0,212,170,0.5); border-radius:3px; margin-right:6px;"></span> <strong style="color:#5ce6c4;">Summary Contributor</strong></span>
        </p>
        <div class="result-text" style="line-height: 2.2; font-size: 1rem; background: rgba(0,0,0,0.4); padding: 24px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.05); box-shadow: inset 0 2px 10px rgba(0,0,0,0.5);">
          ${attentionHtml}
        </div>
      </div>
    `;
  }

  container.innerHTML = html;
}



function renderEntityTags(entities) {
  let html = "";
  // Sort by priority
  const priority = ["DISEASE", "SYMPTOM", "DRUG", "PROCEDURE", "ANATOMY", "LAB_VALUE", "DOSAGE", "SEVERITY"];
  const sortedKeys = Object.keys(entities).sort((a, b) => {
    const ia = priority.indexOf(a), ib = priority.indexOf(b);
    return (ia === -1 ? 99 : ia) - (ib === -1 ? 99 : ib);
  });

  sortedKeys.forEach(label => {
    const words = entities[label];
    if (words.length === 0) return;
    const colorClass = ENTITY_COLORS[label] || "entity-default";
    const icon = ENTITY_ICONS[label] || "🏷️";
    html += `
      <div class="entity-group">
        <div class="entity-label" style="color:inherit;">
          ${icon} <span>${label}</span>
          <span style="opacity:0.5; font-weight:400;">(${words.length})</span>
        </div>
        <div class="entity-tags">
          ${words.map(w => `<span class="entity-tag ${colorClass}">${escapeHtml(w)}</span>`).join("")}
        </div>
      </div>
    `;
  });
  return html;
}

// ── Helpers ────────────────────────────────────────────────────

function clearResults(section) {
  document.getElementById(`${section}-results`).innerHTML = "";
  document.getElementById(`${section}-input`).value = "";
  if (section === 'pipeline') {
    const uploadName = document.getElementById("file-upload-name");
    if (uploadName) uploadName.textContent = "";
  }
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}
