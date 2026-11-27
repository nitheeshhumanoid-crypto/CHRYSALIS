import os
import shutil
import re

html_path = r"D:\Chrysalis\ChrysalisDashboard.html"

with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

# 1. Ensure Google Fonts includes Montserrat, Inter, and JetBrains Mono
old_font = "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap"
old_font2 = "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;1,400&display=swap"
new_font = "https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@300;400;500;600;700&display=swap"

if old_font in html:
    html = html.replace(old_font, new_font)
if old_font2 in html:
    html = html.replace(old_font2, new_font)

# 2. Add Typography rules, Input focus styling, Hidden Scrollbars, and Standalone Safe Dose Box CSS
extra_css = """
        /* =========================================================================
           ADVANCED TYPOGRAPHY & INTERACTIVE FOCUS STATES (Montserrat / Inter / Mono)
           ========================================================================= */
        .header-title, .section-header, .chart-title, .pinn-label, .metric-label, .stepper-label {
            font-family: 'Montserrat', sans-serif !important;
            font-weight: 300 !important;
            letter-spacing: 1.5px !important;
        }

        .metric-sub, .unit, .delta-tag, .hud-corner, .viewport-status-tag, .unit-sm, .safe-dose-badge {
            font-family: 'Inter', sans-serif !important;
        }

        .metric-val, .pinn-val, .param-input, .tabular-nums, #hud-status-badge {
            font-family: 'JetBrains Mono', monospace !important;
            font-variant-numeric: tabular-nums !important;
        }

        /* Fixed Input Field Sizes & Visual Focus State (Top-Right Cluster) */
        .param-input {
            width: 58px !important;
            min-width: 58px !important;
            max-width: 58px !important;
            padding: 3px 6px !important;
            background: rgba(11, 13, 22, 0.85) !important;
            border: 1px solid rgba(255, 255, 255, 0.18) !important;
            border-radius: 3px !important;
            color: #F1F5F9 !important;
            font-size: 11px !important;
            text-align: center !important;
            transition: border-color 0.15s ease, box-shadow 0.15s ease, background 0.15s ease !important;
            cursor: text !important;
        }

        .param-input-id {
            width: 76px !important;
            min-width: 76px !important;
            max-width: 76px !important;
            text-transform: uppercase !important;
            font-weight: 600 !important;
        }

        .param-input:focus {
            border-color: #06B6D4 !important;
            box-shadow: 0 0 10px rgba(6, 182, 212, 0.50), inset 0 0 4px rgba(6, 182, 212, 0.3) !important;
            outline: none !important;
            background: rgba(15, 23, 42, 0.95) !important;
        }

        /* Left Panel (PK-PD Metrics) & Scrollbar Hiding with Mouse-Wheel Retention */
        #clinical-sidebar, .panel-left, .panel-scroll, .telemetry-card-container, #left-panel {
            scrollbar-width: none !important; /* Firefox */
            -ms-overflow-style: none !important; /* IE and Edge */
            overflow-y: auto !important;
            background: rgba(255, 255, 255, 0.05) !important;
            backdrop-filter: blur(16px) saturate(180%) !important;
            -webkit-backdrop-filter: blur(16px) saturate(180%) !important;
            border-right: 1px solid rgba(255, 255, 255, 0.40) !important;
        }

        #clinical-sidebar::-webkit-scrollbar, .panel-left::-webkit-scrollbar, .panel-scroll::-webkit-scrollbar, .telemetry-card-container::-webkit-scrollbar, #left-panel::-webkit-scrollbar {
            display: none !important; /* Chrome, Safari, Opera */
            width: 0 !important;
            height: 0 !important;
        }

        /* Bottom Panel (Graphs) Glassmorphism */
        #chart-container {
            background: rgba(11, 13, 22, 0.82) !important;
            backdrop-filter: blur(16px) saturate(180%) !important;
            -webkit-backdrop-filter: blur(16px) saturate(180%) !important;
            border: 1px solid rgba(255, 255, 255, 0.40) !important;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.55) !important;
        }

        /* Top Navigation Bar: Middle-Left Alignment */
        #clinical-topbar {
            background: rgba(11, 13, 22, 0.88) !important;
            backdrop-filter: blur(16px) saturate(180%) !important;
            -webkit-backdrop-filter: blur(16px) saturate(180%) !important;
            border-bottom: 1px solid rgba(255, 255, 255, 0.20) !important;
        }

        .header-left {
            display: flex !important;
            align-items: center !important;
            justify-content: flex-start !important;
            gap: 12px !important;
        }

        /* Dedicated Standalone Safe Dose Glass Box (Top-Right) */
        .glass-safe-dose-card {
            background: rgba(16, 185, 129, 0.10) !important;
            backdrop-filter: blur(16px) !important;
            -webkit-backdrop-filter: blur(16px) !important;
            border: 1px solid #10B981 !important;
            box-shadow: 0 0 16px rgba(16, 185, 129, 0.35), 0 4px 16px rgba(0, 0, 0, 0.45) !important;
            border-radius: 4px;
            padding: 3px 14px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            min-width: 125px;
            cursor: default;
            transition: transform 0.15s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.15s cubic-bezier(0.16, 1, 0.3, 1);
        }

        .glass-safe-dose-card:hover {
            transform: translateY(-2px) scale(1.02);
            box-shadow: 0 0 24px rgba(16, 185, 129, 0.55), 0 6px 20px rgba(0, 0, 0, 0.6) !important;
        }

        .safe-dose-label {
            font-family: 'Montserrat', sans-serif !important;
            font-size: 8px !important;
            font-weight: 600 !important;
            letter-spacing: 1.5px !important;
            color: #6EE7B7 !important;
            text-transform: uppercase !important;
            line-height: 1;
        }

        .safe-dose-val {
            font-family: 'Montserrat', sans-serif !important;
            font-size: 18px !important;
            font-weight: 700 !important;
            color: #ECFDF5 !important;
            line-height: 1.15;
            margin: 1px 0;
            text-shadow: 0 0 10px rgba(16, 185, 129, 0.5);
        }

        .safe-dose-badge {
            font-family: 'Inter', sans-serif !important;
            font-size: 7.5px !important;
            color: #34D399 !important;
            font-weight: 600 !important;
            letter-spacing: 0.5px !important;
            line-height: 1;
        }
"""

# Replace or inject extra_css
if "ADVANCED TYPOGRAPHY & INTERACTIVE FOCUS STATES" in html:
    # Replace existing block
    pattern = r"/\* =========================================================================\s+ADVANCED TYPOGRAPHY & INTERACTIVE FOCUS STATES.*?</style>"
    html = re.sub(pattern, extra_css.strip() + "\n    </style>", html, flags=re.DOTALL)
else:
    html = html.replace("    </style>", extra_css + "\n    </style>", 1)

# 3. Ensure Patient ID is in Stepper Cluster
old_stepper = """                <div class="param-stepper-cluster">
                    <!-- Weight -->"""

new_stepper = """                <div class="param-stepper-cluster">
                    <!-- Patient ID -->
                    <div class="stepper-box">
                        <span class="stepper-label">PATIENT</span>
                        <input type="text" id="patient-id" class="param-input param-input-id" value="PT-8042" placeholder="PT-8042" onchange="triggerRecalibration()">
                    </div>

                    <!-- Weight -->"""

if 'id="patient-id"' not in html and old_stepper in html:
    html = html.replace(old_stepper, new_stepper, 1)

# 4. Insert Standalone Safe Dose Box in Header Right
old_header_right = """            <!-- Right: Industrial Controls -->
            <div class="header-right">"""

new_header_right = """            <!-- Right: Industrial Controls & Dedicated Safe Dose Card -->
            <div class="header-right">
                <!-- Dedicated Standalone Safe Dose Glass Box -->
                <div id="standalone-safe-dose-box" class="glass-safe-dose-card">
                    <div class="safe-dose-label">SAFE DOSE</div>
                    <div class="safe-dose-val"><span id="top-safe-dose-val">16.1</span> <span class="unit-sm">mg</span></div>
                    <div class="safe-dose-badge">AUTOGRAD OPTIMAL</div>
                </div>"""

if 'id="standalone-safe-dose-box"' not in html and old_header_right in html:
    html = html.replace(old_header_right, new_header_right, 1)

# 5. Clean up brackets across text and labels
html = html.replace("[ DEMO: ON ]", "DEMO: ON")
html = html.replace("[ DEMO: OFF ]", "DEMO: OFF")
html = html.replace("[ RECALIBRATE CLINICAL TWIN ]", "RECALIBRATE CLINICAL TWIN")
html = html.replace("[ RECALIBRATING... ]", "RECALIBRATING...")

# 6. Ensure triggerRecalibration reads patient_id
if "patient_id: document.getElementById('patient-id')" not in html:
    html = html.replace(
        "weight_kg: parseFloat(document.getElementById('patient-weight').value) || 70.0,",
        "patient_id: (document.getElementById('patient-id') ? document.getElementById('patient-id').value : 'PT-8042').trim(),\n            weight_kg: parseFloat(document.getElementById('patient-weight').value) || 70.0,"
    )

# 7. Ensure renderTelemetryCards syncs top-safe-dose-val and patient-id
if "topDoseEl.textContent = safeDose.toFixed(1)" not in html:
    html = html.replace(
        "if (doseEl) doseEl.textContent = safeDose.toFixed(1);",
        "if (doseEl) doseEl.textContent = safeDose.toFixed(1);\n            const topDoseEl = document.getElementById('top-safe-dose-val');\n            if (topDoseEl) topDoseEl.textContent = safeDose.toFixed(1);"
    )

# 8. Save updated HTML to ChrysalisDashboard.html
with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)
print(f"[SUCCESS] Updated base template: {html_path}")

# 9. Sync to ALL deployment locations including dist, _internal, and root
destinations = [
    r"D:\Chrysalis\live_3d_preview.html",
    r"D:\Chrysalis\dist\ChrysalisTwin\live_3d_preview.html",
    r"D:\Chrysalis\dist\ChrysalisTwin\ChrysalisDashboard.html",
    r"D:\Chrysalis\dist\ChrysalisTwin\_internal\live_3d_preview.html",
    r"D:\Chrysalis\dist\ChrysalisTwin\_internal\ChrysalisDashboard.html",
    r"D:\Chrysalis\ChrysalisTwin\live_3d_preview.html",
    r"D:\Chrysalis\ChrysalisTwin\ChrysalisDashboard.html",
]

for dest in destinations:
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[SUCCESS] Deployed updated clinical workstation HTML to: {dest}")
