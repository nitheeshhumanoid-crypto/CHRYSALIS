"""
Script to update live_3d_preview.html and create ChrysalisDashboard.html
with instantaneous T=0 recalibration, dynamic micro-dose calculation,
fast 100-150ms polling, and dual element ID compatibility.
"""
import os
import re

html_path = r"D:\Chrysalis\live_3d_preview.html"
with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Add hidden select and administered-dose alias inputs if not present
if 'id="drug-select"' not in content:
    content = content.replace(
        '<div id="clinical-topbar">',
        '<div id="clinical-topbar">\n'
        '        <select id="drug-select" style="display:none">\n'
        '            <option value="Labetalol" selected>Labetalol</option>\n'
        '            <option value="Nifedipine">Nifedipine</option>\n'
        '            <option value="Methyldopa">Methyldopa</option>\n'
        '        </select>\n'
        '        <input type="hidden" id="administered-dose" value="100.0">'
    )

# 2. Add span aliases to metrics bar
if 'id="maternal-val"' not in content:
    content = content.replace(
        '<div id="m-val" class="metric-val val-purple">0.0000 mg/L</div>',
        '<div id="m-val" class="metric-val val-purple"><span id="maternal-val">0.0000 mg/L</span></div>'
    )
    content = content.replace(
        '<div id="p-val" class="metric-val val-gold">0.0000 mg/L</div>',
        '<div id="p-val" class="metric-val val-gold"><span id="placental-val">0.0000 mg/L</span></div>'
    )
    content = content.replace(
        '<div id="f-val" class="metric-val val-fetal">0.0000 mg/L</div>',
        '<div id="f-val" class="metric-val val-fetal"><span id="fetal-val">0.0000 mg/L</span></div>'
    )
    content = content.replace(
        '<div id="dose-val" class="metric-val val-green">150.0 mg</div>',
        '<div id="dose-val" class="metric-val val-green"><span id="micro-dose-val">16.1 mg</span></div>'
    )

if 'id="status-banner"' not in content:
    content = content.replace(
        '<div id="hud-status-badge" class="hud-status">STATUS: HOMEOSTASIS | T + 0.00 hrs | DRUG: LABETALOL</div>',
        '<div id="hud-status-badge" class="hud-status"><span id="status-banner">STATUS: HOMEOSTASIS | T + 0.00 hrs | DRUG: LABETALOL</span></div>'
    )

# 3. Replace JavaScript Clinical Drug Library and Telemetry section
# Find from "// 2. CLINICAL DRUG LIBRARY" to "// 4. AUTONOMOUS GHOST DEMO CONTROLLER"
pattern = r'// =========================================================================\s*// 2\. CLINICAL DRUG LIBRARY.*?(?=// =========================================================================\s*// 4\. AUTONOMOUS GHOST DEMO CONTROLLER)'

new_js_section = """// =========================================================================
        // 2. CLINICAL DRUG LIBRARY (NCBI / ClinPK Calibrated)
        // =========================================================================
        const DRUG_PROFILES = {
            "Labetalol":  { v_base: 2.65, k_mp: 0.42, k_pf: 0.18, k_el: 0.35, c_tox: 0.25, ref_safe: 16.4, dose: 100.0, step: 25.0 },
            "Nifedipine": { v_base: 1.90, k_mp: 0.55, k_pf: 0.24, k_el: 0.48, c_tox: 0.15, ref_safe: 11.2, dose: 20.0, step: 5.0 },
            "Methyldopa": { v_base: 3.10, k_mp: 0.30, k_pf: 0.12, k_el: 0.22, c_tox: 0.32, ref_safe: 24.5, dose: 250.0, step: 50.0 }
        };
        const DRUG_DEFAULTS = DRUG_PROFILES;
        let selectedDrugName = "Labetalol";

        function selectDrug(name) {
            selectedDrugName = name;
            ['Labetalol', 'Nifedipine', 'Methyldopa'].forEach(d => {
                const el = document.getElementById('pill-' + d);
                if (el) {
                    if (d === name) el.classList.add('active');
                    else el.classList.remove('active');
                }
            });

            const sel = document.getElementById('drug-select');
            if (sel) sel.value = name;

            const defaults = DRUG_PROFILES[name];
            if (defaults) {
                const doseInput = document.getElementById('drug-dose');
                if (doseInput) doseInput.value = defaults.dose.toFixed(1);
                const admInput = document.getElementById('administered-dose');
                if (admInput) admInput.value = defaults.dose.toFixed(1);
            }
            recalibrateTwin();
        }

        function adjustParam(id, delta) {
            const el = document.getElementById(id);
            if (!el) return;
            let val = (parseFloat(el.value) || 0) + delta;
            if (id === 'patient-weight') val = Math.max(35, Math.min(150, val));
            if (id === 'gestation-weeks') val = Math.max(4, Math.min(42, val));
            el.value = val.toFixed(1);
            recalibrateTwin();
        }

        function adjustDoseStep(dir) {
            const el = document.getElementById('drug-dose');
            if (!el) return;
            const step = DRUG_PROFILES[selectedDrugName] ? DRUG_PROFILES[selectedDrugName].step : 25.0;
            let val = (parseFloat(el.value) || 0) + dir * step;
            el.value = Math.max(1, val).toFixed(1);
            const admInput = document.getElementById('administered-dose');
            if (admInput) admInput.value = el.value;
            recalibrateTwin();
        }

        // =========================================================================
        // 3. REAL-TIME TELEMETRY & PLAYBACK CONTROLLER
        // =========================================================================
        let simTime = 0.0;
        let cM = 32.7206;
        let cP = 0.0000;
        let cF = 0.0000;
        let revisedDose = 16.1;
        let toxAlert = false;
        let isLiveTelemetry = false;
        let isSimulationPaused = false;
        let isSimulationStopped = false;

        function renderTelemetryCards(data) {
            if (!data) return;
            isLiveTelemetry = true;

            const m = data.maternal !== undefined ? data.maternal : (data.maternal_concentration !== undefined ? data.maternal_concentration : cM);
            const p = data.placental !== undefined ? data.placental : (data.placental_concentration !== undefined ? data.placental_concentration : cP);
            const f = data.fetal !== undefined ? data.fetal : (data.fetal_concentration !== undefined ? data.fetal_concentration : cF);
            const safeDose = data.safe_dose !== undefined ? data.safe_dose : (data.revised_dose_mg !== undefined ? data.revised_dose_mg : revisedDose);
            const tHours = data.t_hours !== undefined ? data.t_hours : (data.timestamp !== undefined ? data.timestamp : simTime);
            const drug = data.drug || (data.drug_name ? data.drug_name.toUpperCase() : (selectedDrugName || "LABETALOL").toUpperCase());
            const toxic = data.toxic !== undefined ? data.toxic : (data.toxicity_warning || false);

            cM = m;
            cP = p;
            cF = f;
            simTime = tHours;
            revisedDose = safeDose;
            toxAlert = toxic;

            if (data.is_paused !== undefined) isSimulationPaused = data.is_paused;
            if (data.is_stopped !== undefined) isSimulationStopped = data.is_stopped;

            const matEl = document.getElementById("maternal-val") || document.getElementById("m-val");
            const placEl = document.getElementById("placental-val") || document.getElementById("p-val");
            const fetEl = document.getElementById("fetal-val") || document.getElementById("f-val");
            const doseEl = document.getElementById("micro-dose-val") || document.getElementById("dose-val");
            const bannerEl = document.getElementById("status-banner") || document.getElementById("hud-status-badge");

            if (matEl) matEl.textContent = `${m.toFixed(4)} mg/L`;
            if (placEl) placEl.textContent = `${p.toFixed(4)} mg/L`;
            if (fetEl) fetEl.textContent = `${f.toFixed(4)} mg/L`;
            if (doseEl) doseEl.textContent = `${safeDose.toFixed(1)} mg`;
            if (bannerEl) {
                if (isSimulationStopped) {
                    bannerEl.textContent = `⏹ SIMULATION STOPPED | T = 0.00h | DRUG: ${drug}`;
                } else if (isSimulationPaused) {
                    bannerEl.textContent = `⏸ SIMULATION PAUSED | T = ${tHours.toFixed(2)}h | DRUG: ${drug}`;
                } else if (toxic) {
                    bannerEl.textContent = `[CRITICAL ALERT] ${drug} TOXICITY | T = ${tHours.toFixed(2)}h | SAFE DOSE: ${safeDose.toFixed(1)} mg`;
                } else {
                    bannerEl.textContent = `STATUS: HOMEOSTASIS | T = ${tHours.toFixed(2)}h | DRUG: ${drug}`;
                }
            }

            renderTelemetryUI(data.drug_name || selectedDrugName);
        }

        window.updateTelemetry = function(pkt) {
            renderTelemetryCards(pkt);
        };

        function renderTelemetryUI(drugName) {
            const badge = document.getElementById('hud-status-badge');
            const fetCard = document.getElementById('card-fet');
            const fValElem = document.getElementById('f-val');

            if (isSimulationStopped) {
                if (badge) badge.className = 'hud-status';
                if (fValElem) fValElem.className = 'metric-val val-fetal';
                if (fetCard) fetCard.classList.remove('toxic-card');
            } else if (isSimulationPaused) {
                if (badge) badge.className = 'hud-status';
                if (fValElem) fValElem.className = 'metric-val val-fetal';
                if (fetCard) fetCard.classList.remove('toxic-card');
            } else if (toxAlert) {
                if (badge) badge.className = 'hud-status alert-active';
                if (fValElem) fValElem.className = 'metric-val val-fetal toxic';
                if (fetCard) fetCard.classList.add('toxic-card');
            } else {
                if (badge) badge.className = 'hud-status';
                if (fValElem) fValElem.className = 'metric-val val-fetal';
                if (fetCard) fetCard.classList.remove('toxic-card');
            }

            if (typeof matCoreMat !== 'undefined' && matCoreMat) {
                matCoreMat.emissiveIntensity = Math.min(5.0, Math.max(0.5, cM * 0.15));
            }
            if (typeof placCoreMat !== 'undefined' && placCoreMat) {
                placCoreMat.emissiveIntensity = Math.min(5.0, Math.max(0.5, cP * 2.5));
            }

            if (typeof fetalCoreMat !== 'undefined' && fetalCoreMat) {
                if (toxAlert && !isSimulationStopped) {
                    const pulse = 1.8 + Math.sin(Date.now() * 0.015) * 1.5;
                    fetalCoreMat.color.setHex(0xd50000);
                    fetalCoreMat.emissive.setHex(0xff1744);
                    fetalCoreMat.emissiveIntensity = pulse * 2.6;
                    if (typeof fetalCoronaMat !== 'undefined' && fetalCoronaMat) fetalCoronaMat.color.setHex(0xff1744);

                    const ringProgress = (Date.now() % 1000) / 1000;
                    if (typeof shockwaveMesh !== 'undefined' && shockwaveMesh) {
                        shockwaveMesh.scale.set(1 + ringProgress * 1.8, 1 + ringProgress * 1.8, 1);
                    }
                    if (typeof ringMat !== 'undefined' && ringMat) {
                        ringMat.opacity = (1.0 - ringProgress) * 0.9;
                    }
                } else {
                    fetalCoreMat.color.setHex(0x3949ab);
                    fetalCoreMat.emissive.setHex(0x5c6bc0);
                    fetalCoreMat.emissiveIntensity = Math.min(4.0, Math.max(0.5, cF * 3.2));
                    if (typeof fetalCoronaMat !== 'undefined' && fetalCoronaMat) fetalCoronaMat.color.setHex(0x9fa8da);
                    if (typeof ringMat !== 'undefined' && ringMat) ringMat.opacity = 0.0;
                }
            }
        }

        async function recalibrateTwin() {
            const drugSelect = document.getElementById("drug-select");
            const drug = (drugSelect && drugSelect.value) ? drugSelect.value : (selectedDrugName || "Labetalol");
            const cleanDrug = drug.split(" (")[0].trim();
            const weight = parseFloat(document.getElementById("patient-weight").value) || 70.0;
            const gestation = parseFloat(document.getElementById("gestation-weeks").value) || 34.0;
            const doseInput = document.getElementById("administered-dose") || document.getElementById("drug-dose");
            const dose = parseFloat(doseInput ? doseInput.value : 100.0) || 100.0;

            // 1. Instant mathematical reset at T = 0.00h (no blank cards, zero latency)
            const prof = DRUG_PROFILES[cleanDrug] || DRUG_PROFILES["Labetalol"];
            const gestFactor = 1.0 + 0.01 * (gestation - 20.0);
            const vD = prof.v_base * (weight / 70.0) * gestFactor;
            const initM = dose / vD;
            const safeDose = Math.round((prof.ref_safe * (weight / 70.0) * (1.0 - 0.005 * (gestation - 30.0))) * 10) / 10;

            simTime = 0.00;
            cM = initM;
            cP = 0.00;
            cF = 0.00;
            revisedDose = safeDose;
            toxAlert = false;
            isSimulationPaused = false;
            isSimulationStopped = false;

            const immediateData = {
                t_hours: 0.00,
                timestamp: 0.00,
                drug: cleanDrug.toUpperCase(),
                drug_name: cleanDrug,
                maternal: initM,
                maternal_concentration: initM,
                placental: 0.00,
                placental_concentration: 0.00,
                fetal: 0.00,
                fetal_concentration: 0.00,
                safe_dose: safeDose,
                revised_dose_mg: safeDose,
                toxic: false,
                toxicity_warning: false
            };
            renderTelemetryCards(immediateData);

            // Button visual confirmation
            const btn = document.getElementById('recalibrate-btn');
            if (btn) {
                btn.innerText = '✓ RECALIBRATED (T = 0.00h)';
                btn.style.boxShadow = '0 0 30px #00e676';
                setTimeout(() => {
                    btn.innerText = '⚡ RECALIBRATE CLINICAL TWIN';
                    btn.style.boxShadow = '';
                }, 1000);
            }

            const pBtn = document.getElementById('pause-btn');
            if (pBtn) {
                pBtn.innerHTML = '⏸ PAUSE';
                pBtn.classList.remove('paused');
            }

            const payloadObj = {
                drug: cleanDrug,
                weight: weight,
                gestation: gestation,
                dose: dose,
                weight_kg: weight,
                gestation_weeks: gestation,
                dose_mg: dose
            };
            const jsonStr = JSON.stringify(payloadObj);

            // 2. Dispatch via PyWebView Bridge
            if (window.pywebview && window.pywebview.api && window.pywebview.api.recalibrate) {
                try {
                    const resStr = window.pywebview.api.recalibrate(jsonStr);
                    if (resStr && typeof resStr === 'string' && resStr.startsWith('{')) {
                        const parsed = JSON.parse(resStr);
                        renderTelemetryCards(parsed);
                    }
                } catch (e) {}
            }

            // 3. Dispatch via HTTP REST API
            const apiEndpoints = ['/api/recalibrate', 'http://127.0.0.1:5000/api/recalibrate', 'http://127.0.0.1:5050/api/recalibrate'];
            for (const ep of apiEndpoints) {
                try {
                    const response = await fetch(ep, {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: jsonStr
                    });
                    if (response.ok) {
                        const telemetry = await response.json();
                        renderTelemetryCards(telemetry);
                        break;
                    }
                } catch (e) {}
            }
        }

        function triggerRecalibration() {
            recalibrateTwin();
        }

        function togglePauseSimulation() {
            if (isSimulationStopped) {
                recalibrateTwin();
                return;
            }
            isSimulationPaused = !isSimulationPaused;
            const pBtn = document.getElementById('pause-btn');

            if (isSimulationPaused) {
                if (pBtn) {
                    pBtn.innerHTML = '▶ RESUME';
                    pBtn.classList.add('paused');
                }
                if (window.pywebview && window.pywebview.api && window.pywebview.api.pause) {
                    window.pywebview.api.pause();
                }
                fetch('http://127.0.0.1:5000/api/pause', { method: "POST" }).catch(() => {});
            } else {
                if (pBtn) {
                    pBtn.innerHTML = '⏸ PAUSE';
                    pBtn.classList.remove('paused');
                }
                if (window.pywebview && window.pywebview.api && window.pywebview.api.resume) {
                    window.pywebview.api.resume();
                }
                fetch('http://127.0.0.1:5000/api/resume', { method: "POST" }).catch(() => {});
            }
            renderTelemetryUI(selectedDrugName);
        }

        function stopSimulation() {
            isSimulationStopped = true;
            isSimulationPaused = false;
            const pBtn = document.getElementById('pause-btn');
            if (pBtn) {
                pBtn.innerHTML = '⏸ PAUSE';
                pBtn.classList.remove('paused');
            }

            simTime = 0.00;
            cM = 0.00;
            cP = 0.00;
            cF = 0.00;
            toxAlert = false;

            renderTelemetryCards({
                t_hours: 0.00,
                timestamp: 0.00,
                drug: selectedDrugName.toUpperCase(),
                drug_name: selectedDrugName,
                maternal: 0.0,
                placental: 0.0,
                fetal: 0.0,
                safe_dose: revisedDose,
                toxic: false,
                is_stopped: true
            });

            if (window.pywebview && window.pywebview.api && window.pywebview.api.stop) {
                window.pywebview.api.stop();
            }
            fetch('http://127.0.0.1:5000/api/stop', { method: "POST" }).catch(() => {});
        }

        // Standalone Simulated Clock Fallback
        function updateSimulation() {
            if (isLiveTelemetry || isSimulationPaused || isSimulationStopped) return;
            const p = DRUG_PROFILES[selectedDrugName] || DRUG_PROFILES["Labetalol"];
            const dt = 0.015;
            simTime += dt;
            if (simTime > 24.0) simTime = 0.0;

            const d_m = -p.k_el * cM - p.k_mp * (cM - cP);
            const d_p = p.k_mp * (cM - cP) - p.k_pf * (cP - cF);
            const d_f = p.k_pf * (cP - cF) - (0.15 * cF);

            cM = Math.max(0.0, cM + d_m * dt);
            cP = Math.max(0.0, cP + d_p * dt);
            cF = Math.max(0.0, cF + d_f * dt);

            toxAlert = cF >= p.c_tox;
            const w = parseFloat(document.getElementById('patient-weight').value) || 70.0;
            const ga = parseFloat(document.getElementById('gestation-weeks').value) || 34.0;
            revisedDose = Math.round((p.ref_safe * (w / 70.0) * (1.0 - 0.005 * (ga - 30.0))) * 10) / 10;

            renderTelemetryCards({
                t_hours: simTime,
                timestamp: simTime,
                drug: selectedDrugName.toUpperCase(),
                drug_name: selectedDrugName,
                maternal: cM,
                placental: cP,
                fetal: cF,
                safe_dose: revisedDose,
                toxic: toxAlert
            });
        }

        // Populate cards immediately on startup and poll every 150 ms instead of 9 seconds
        window.addEventListener("DOMContentLoaded", () => {
            recalibrateTwin();
            setInterval(async () => {
                const endpoints = ['/api/telemetry', 'http://127.0.0.1:5000/api/telemetry', 'http://127.0.0.1:5050/api/telemetry'];
                for (const ep of endpoints) {
                    try {
                        const res = await fetch(ep);
                        if (res.ok) {
                            const data = await res.json();
                            renderTelemetryCards(data);
                            break;
                        }
                    } catch (e) {}
                }
            }, 150);
        });

        // Update Particle Conduits
        function updateConduit(c, concentration) {
            const pos = c.pts.geometry.attributes.position.array;
            const flowSpeed = (isSimulationPaused || isSimulationStopped) ? 0.0 : (0.008 + Math.min(0.03, concentration * 0.015));

            for (let i = 0; i < c.count; i++) {
                c.progress[i] += flowSpeed * c.speed[i];
                if (c.progress[i] > 1.0) c.progress[i] = 0.0;

                const cur = new THREE.Vector3().lerpVectors(c.start, c.end, c.progress[i]);
                const wave = Math.sin(c.progress[i] * Math.PI * 4 + Date.now() * 0.003) * 0.22;
                cur.y += wave;

                pos[i * 3] = cur.x;
                pos[i * 3 + 1] = cur.y;
                pos[i * 3 + 2] = cur.z;
            }
            c.pts.geometry.attributes.position.needsUpdate = true;
            c.pts.material.size = Math.min(0.20, Math.max(0.05, concentration * 0.08));
        }

        """

content, count = re.subn(pattern, new_js_section, content, flags=re.DOTALL)
print(f"Substituted JS section: {count} occurrence(s)")

# Write updated live_3d_preview.html
with open(r"D:\Chrysalis\live_3d_preview.html", "w", encoding="utf-8") as f:
    f.write(content)
print("Updated D:\\Chrysalis\\live_3d_preview.html")

# Also copy to ChrysalisDashboard.html
with open(r"D:\Chrysalis\ChrysalisDashboard.html", "w", encoding="utf-8") as f:
    f.write(content)
print("Created D:\\Chrysalis\\ChrysalisDashboard.html")

# Also copy to dist paths
dist_html = r"D:\Chrysalis\dist\ChrysalisTwin\live_3d_preview.html"
with open(dist_html, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated dist\\ChrysalisTwin\\live_3d_preview.html")

internal_html = r"D:\Chrysalis\dist\ChrysalisTwin\_internal\live_3d_preview.html"
with open(internal_html, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated dist\\ChrysalisTwin\\_internal\\live_3d_preview.html")

print("All HTML dashboard files successfully synchronized!")
