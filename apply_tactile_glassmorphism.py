import os

html_path = r"D:\Chrysalis\ChrysalisDashboard.html"
preview_path = r"D:\Chrysalis\live_3d_preview.html"

with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

# 1. Add Glassmorphism, 1.02x Hover Elevation, and Tactile Click Ripple CSS before </style>
tactile_css = """
        /* =========================================================================
           TACTILE GLASSMORPHISM, ELEVATION & CLICK RIPPLE ENGINE
           ========================================================================= */
        .bento-card, .metric-card, #clinical-topbar, #sidebar-container, #metrics-bar, #chart-container, #hud-status-badge {
            background: rgba(11, 13, 22, 0.78) !important;
            backdrop-filter: blur(16px) saturate(180%) !important;
            -webkit-backdrop-filter: blur(16px) saturate(180%) !important;
            border: 1px solid rgba(255, 255, 255, 0.12) !important;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.45) !important;
        }

        /* Tactile Hover Elevation (1.02x Scale + Shadow Lift) */
        .bento-card, .metric-card, .industrial-btn, .drug-pill, .step-btn {
            transition: transform 0.15s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.15s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.15s ease !important;
            will-change: transform, box-shadow;
            position: relative;
            overflow: hidden;
        }

        .bento-card:hover, .metric-card:hover {
            transform: translateY(-2px) scale(1.02) !important;
            box-shadow: 0 14px 35px rgba(0, 0, 0, 0.75), 0 0 15px rgba(139, 92, 246, 0.20) !important;
            border-color: rgba(255, 255, 255, 0.25) !important;
            z-index: 30;
        }

        .industrial-btn:hover, .drug-pill:hover, .step-btn:hover {
            transform: translateY(-1px) scale(1.03) !important;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.6) !important;
        }

        /* Real-Time User Click Ripple Effect */
        .tactile-ripple {
            position: absolute;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(255, 255, 255, 0.50) 0%, rgba(139, 92, 246, 0.35) 50%, rgba(255, 255, 255, 0) 100%);
            transform: scale(0);
            pointer-events: none;
            animation: tactile-ripple-anim 0.35s cubic-bezier(0.1, 0.8, 0.3, 1) forwards;
            z-index: 100;
        }

        @keyframes tactile-ripple-anim {
            to {
                transform: scale(4);
                opacity: 0;
            }
        }
    </style>
"""

html = html.replace("    </style>", tactile_css, 1)

# 2. Remove brackets and emojis from buttons
html = html.replace("<span>[ RECALIBRATE TWIN ]</span>", "<span>RECALIBRATE CLINICAL TWIN</span>")
html = html.replace(">[ PAUSE ]<", ">PAUSE<")
html = html.replace(">[ STOP ]<", ">STOP<")
html = html.replace(">[ AUDIO: OFF ]<", ">AUDIO: OFF<")
html = html.replace("`<span>[ ACTIVE // T=0.00h ]</span>`", "`<span>ACTIVE // T=0.00h</span>`")
html = html.replace("`[ PAUSE ]`", "`PAUSE`")
html = html.replace("`[ RESUME ]`", "`RESUME`")
html = html.replace("'[ PAUSE ]'", "'PAUSE'")
html = html.replace("'[ RESUME ]'", "'RESUME'")

# 3. Clean up metric card labels (brackets removed)
html = html.replace("MATERNAL STREAM (C_m)", "MATERNAL STREAM")
html = html.replace("PLACENTAL BARRIER (C_p)", "PLACENTAL BARRIER")
html = html.replace("FETAL CIRCULATION (C_f)", "FETAL CIRCULATION")
html = html.replace("EDGE-AI SAFE TITRATION", "RECOMMENDED SAFE DOSE")
html = html.replace("Dynamic Safety Ceiling", "Dedicated Safe Dose Glass Box")

# 4. Clean up status banner text in JS (no brackets, no emojis)
old_banner_stopped = "bannerEl.textContent = `\u23f9 SIMULATION STOPPED | T = 0.00h | DRUG: ${drug}`;"
new_banner_stopped = "bannerEl.textContent = `SIMULATION STOPPED - T = 0.00h - DRUG: ${drug}`;"
html = html.replace(old_banner_stopped, new_banner_stopped)

old_banner_paused = "bannerEl.textContent = `\u23f8 SIMULATION PAUSED | T = ${tHours.toFixed(2)}h | DRUG: ${drug}`;"
new_banner_paused = "bannerEl.textContent = `SIMULATION PAUSED - T = ${tHours.toFixed(2)}h - DRUG: ${drug}`;"
html = html.replace(old_banner_paused, new_banner_paused)

old_banner_toxic = "bannerEl.textContent = `[CRITICAL ALERT] ${drug} TOXICITY BREACH | T = ${tHours.toFixed(2)}h | TITRATING SAFE DOSE: ${safeDose.toFixed(1)} mg`;"
new_banner_toxic = "bannerEl.textContent = `CRITICAL FETAL TOXICITY WARNING`;"
html = html.replace(old_banner_toxic, new_banner_toxic)

old_banner_homeostasis = "bannerEl.textContent = `STATUS: HOMEOSTASIS | T = ${tHours.toFixed(2)}h | DRUG: ${drug}`;"
new_banner_homeostasis = "bannerEl.textContent = `STATUS: HOMEOSTASIS`;"
html = html.replace(old_banner_homeostasis, new_banner_homeostasis)

# 5. Add 1.5s Recalibrate Cooldown in JS and Global Click Ripple
script_hook = """
        // =========================================================================
        // REAL-TIME USER INTERACTION: TACTILE RIPPLE & 1.5s COOLDOWN
        // =========================================================================
        document.addEventListener('pointerdown', function(e) {
            const target = e.target.closest('.metric-card, .bento-card, .industrial-btn, .drug-pill, .step-btn');
            if (!target) return;
            const rect = target.getBoundingClientRect();
            const ripple = document.createElement('span');
            ripple.className = 'tactile-ripple';
            const size = Math.max(rect.width, rect.height) * 1.5;
            ripple.style.width = ripple.style.height = `${size}px`;
            ripple.style.left = `${e.clientX - rect.left - size / 2}px`;
            ripple.style.top = `${e.clientY - rect.top - size / 2}px`;
            target.appendChild(ripple);
            setTimeout(() => ripple.remove(), 400);
        });

        // 1.5-second Cooldown Guard on Recalibrate Button
        let isRecalibrating = false;
        function triggerRecalibration() {
            if (isRecalibrating) return;
            isRecalibrating = true;
            const btn = document.getElementById('recalibrate-btn');
            if (btn) {
                btn.style.opacity = '0.5';
                btn.style.pointerEvents = 'none';
                btn.innerHTML = `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg><span>RECALIBRATING...</span>`;
            }
            recalibrateTwin();
            setTimeout(() => {
                isRecalibrating = false;
                if (btn) {
                    btn.style.opacity = '1';
                    btn.style.pointerEvents = 'auto';
                    btn.innerHTML = `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg><span>RECALIBRATE CLINICAL TWIN</span>`;
                }
            }, 1500);
        }
    </script>
"""

html = html.replace("    </script>", script_hook, 1)

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)

with open(preview_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"[SUCCESS] Updated {html_path} and {preview_path} with tactile glassmorphism, 1.02x hover elevation, ripple, and clean typography.")
