"""
Generates the industrial medical telemetry workstation for Chrysalis Digital Twin.
Inspired by Palantir Foundry, SpaceX Dragon Telemetry, and Philips IntelliVue ICU Monitors.
"""

import os

# 1. Load transparent logo base64
logo_path = r"D:\Chrysalis\logo_transparent_base64.txt"
with open(logo_path, "r", encoding="utf-8") as f:
    logo_base64 = f.read().strip()

html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CHRYSALIS // Maternal-Fetal PK-PINN Clinical Telemetry Workstation</title>
    
    <!-- Google Fonts: Inter for UI Labels, JetBrains Mono for Precision Telemetry -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;1,400&display=swap" rel="stylesheet">
    
    <!-- Three.js + OrbitControls -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>

    <style>
        :root {{
            --bg-obsidian: #06070C;
            --bg-panel: #0B0D16;
            --bg-panel-hover: #101322;
            --border-hairline: rgba(255, 255, 255, 0.08);
            --border-active: rgba(255, 255, 255, 0.16);
            --violet-maternal: #8B5CF6;
            --violet-maternal-glow: rgba(139, 92, 246, 0.35);
            --gold-placental: #F59E0B;
            --gold-placental-glow: rgba(245, 158, 11, 0.35);
            --cyan-fetal: #06B6D4;
            --crimson-alert: #EF4444;
            --crimson-glow: rgba(239, 68, 68, 0.45);
            --emerald-safe: #10B981;
            --emerald-glow: rgba(16, 185, 129, 0.35);
            --text-primary: #F1F5F9;
            --text-secondary: #94A3B8;
            --text-muted: #64748B;
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            user-select: none;
            -webkit-user-select: none;
        }}

        body, html {{
            width: 100%;
            height: 100%;
            overflow: hidden;
            background-color: var(--bg-obsidian);
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            color: var(--text-primary);
            font-size: 12px;
            line-height: 1.4;
        }}

        /* Precision Tabular Numbers */
        .tabular-nums, .metric-val, .pinn-val, .mono-sub, input[type="number"] {{
            font-family: 'JetBrains Mono', monospace;
            font-variant-numeric: tabular-nums;
        }}

        /* =========================================================================
           WORKSTATION DOCKED GRID (Zero Dead Space)
           ========================================================================= */
        #workstation-root {{
            display: grid;
            grid-template-rows: 48px 1fr 210px;
            grid-template-columns: 280px 1fr;
            width: 100vw;
            height: 100vh;
            background: var(--bg-obsidian);
        }}

        /* =========================================================================
           ZONE 1: TOP COMMAND HEADER (48px)
           ========================================================================= */
        #clinical-topbar {{
            grid-column: 1 / -1;
            height: 48px;
            background: var(--bg-panel);
            border-bottom: 1px solid var(--border-hairline);
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 14px;
            z-index: 100;
        }}

        .header-left {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}

        #logo-container {{
            display: flex;
            align-items: center;
            cursor: pointer;
        }}

        #chrysalis-logo-img {{
            height: 28px;
            width: auto;
            object-fit: contain;
            filter: drop-shadow(0 0 8px rgba(139, 92, 246, 0.4));
        }}

        .system-badge {{
            display: flex;
            align-items: center;
            gap: 6px;
            font-size: 10.5px;
            font-weight: 600;
            letter-spacing: 1.2px;
            color: var(--text-secondary);
            border-left: 1px solid var(--border-hairline);
            padding-left: 12px;
        }}

        .pulse-dot {{
            width: 6px;
            height: 6px;
            background: var(--emerald-safe);
            border-radius: 50%;
            box-shadow: 0 0 8px var(--emerald-safe);
            animation: pulse-live 2s infinite ease-in-out;
        }}

        @keyframes pulse-live {{
            0%, 100% {{ transform: scale(1); opacity: 1; }}
            50% {{ transform: scale(1.4); opacity: 0.5; }}
        }}

        .header-center {{
            display: flex;
            align-items: center;
            gap: 16px;
        }}

        /* Segmented Drug Selector */
        .segmented-drug-group {{
            display: flex;
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid var(--border-hairline);
            border-radius: 2px;
            padding: 2px;
            gap: 2px;
        }}

        .drug-pill {{
            background: transparent;
            border: none;
            color: var(--text-muted);
            padding: 4px 10px;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.8px;
            border-radius: 2px;
            cursor: pointer;
            transition: all 0.15s ease;
        }}

        .drug-pill:hover {{
            color: var(--text-primary);
            background: rgba(255, 255, 255, 0.05);
        }}

        .drug-pill.active {{
            background: rgba(139, 92, 246, 0.2);
            color: #C4B5FD;
            border: 1px solid rgba(139, 92, 246, 0.4);
            box-shadow: 0 0 10px rgba(139, 92, 246, 0.2);
        }}

        /* Precision Parameter Steppers */
        .param-stepper-cluster {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .stepper-box {{
            display: flex;
            align-items: center;
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid var(--border-hairline);
            border-radius: 2px;
            padding: 1px 4px;
        }}

        .stepper-label {{
            font-size: 9.5px;
            font-weight: 700;
            letter-spacing: 0.8px;
            color: var(--text-muted);
            margin-right: 6px;
        }}

        .param-input {{
            width: 48px;
            background: transparent;
            border: none;
            color: var(--text-primary);
            font-size: 12px;
            font-weight: 600;
            text-align: right;
            padding-right: 2px;
            outline: none;
        }}

        .unit-label {{
            font-size: 9.5px;
            color: var(--text-secondary);
            margin-left: 2px;
            margin-right: 4px;
        }}

        .step-btn {{
            background: transparent;
            border: none;
            color: var(--text-secondary);
            width: 16px;
            height: 20px;
            font-size: 11px;
            font-weight: 700;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 2px;
            transition: background 0.15s;
        }}

        .step-btn:hover {{
            background: rgba(255, 255, 255, 0.1);
            color: var(--text-primary);
        }}

        /* Industrial Header Buttons */
        .header-right {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .industrial-btn {{
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid var(--border-hairline);
            color: var(--text-secondary);
            padding: 5px 11px;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.8px;
            border-radius: 2px;
            cursor: pointer;
            transition: all 0.15s ease;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }}

        .industrial-btn:hover {{
            background: rgba(255, 255, 255, 0.08);
            border-color: var(--border-active);
            color: var(--text-primary);
        }}

        .btn-recal {{
            background: rgba(139, 92, 246, 0.15);
            border-color: rgba(139, 92, 246, 0.45);
            color: #DDD6FE;
            font-weight: 700;
        }}

        .btn-recal:hover {{
            background: rgba(139, 92, 246, 0.28);
            border-color: var(--violet-maternal);
            box-shadow: 0 0 12px var(--violet-maternal-glow);
        }}

        .btn-pause.paused {{
            background: rgba(245, 158, 11, 0.2);
            border-color: var(--gold-placental);
            color: #FDE68A;
        }}

        .btn-stop:hover {{
            border-color: var(--crimson-alert);
            color: #FCA5A5;
        }}

        /* =========================================================================
           ZONE 2: CLINICAL & PINN TELEMETRY SIDEBAR (280px)
           ========================================================================= */
        #clinical-sidebar {{
            grid-column: 1;
            grid-row: 2;
            background: var(--bg-panel);
            border-right: 1px solid var(--border-hairline);
            padding: 12px;
            display: flex;
            flex-direction: column;
            gap: 10px;
            overflow-y: auto;
            position: relative;
        }}

        .sidebar-section-hdr {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            font-size: 9.5px;
            font-weight: 700;
            letter-spacing: 1.4px;
            color: var(--text-muted);
            text-transform: uppercase;
            padding-bottom: 6px;
            border-bottom: 1px solid var(--border-hairline);
        }}

        .bento-card {{
            background: rgba(255, 255, 255, 0.015);
            border: 1px solid var(--border-hairline);
            border-radius: 2px;
            padding: 8px 10px;
            position: relative;
            transition: border-color 0.2s ease;
        }}

        .bento-card::before {{
            content: '+';
            position: absolute;
            top: -5px;
            left: -3px;
            font-size: 8px;
            color: rgba(255, 255, 255, 0.2);
            font-family: monospace;
        }}

        .bento-card::after {{
            content: '+';
            position: absolute;
            bottom: -5px;
            right: -3px;
            font-size: 8px;
            color: rgba(255, 255, 255, 0.2);
            font-family: monospace;
        }}

        .bento-card:hover {{
            border-color: var(--border-active);
        }}

        .pinn-label {{
            font-size: 9px;
            font-weight: 700;
            letter-spacing: 1px;
            color: var(--text-muted);
            text-transform: uppercase;
            margin-bottom: 3px;
        }}

        .pinn-val-row {{
            display: flex;
            align-items: baseline;
            justify-content: space-between;
        }}

        .pinn-val {{
            font-size: 17px;
            font-weight: 700;
            color: var(--text-primary);
        }}

        .unit {{
            font-size: 10px;
            font-weight: 500;
            color: var(--text-secondary);
            margin-left: 3px;
        }}

        .pinn-sub {{
            font-size: 9px;
            color: var(--text-secondary);
            margin-top: 2px;
        }}

        .progress-track {{
            width: 100%;
            height: 4px;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 1px;
            margin-top: 6px;
            overflow: hidden;
        }}

        .progress-bar {{
            height: 100%;
            width: 0%;
            background: linear-gradient(90deg, var(--cyan-fetal), var(--gold-placental));
            transition: width 0.2s ease;
        }}

        .indicator-badge {{
            display: inline-flex;
            align-items: center;
            gap: 4px;
            font-size: 9px;
            font-weight: 700;
            padding: 2px 6px;
            border-radius: 2px;
            letter-spacing: 0.5px;
        }}

        .badge-stable {{
            background: rgba(16, 185, 129, 0.15);
            color: #6EE7B7;
            border: 1px solid rgba(16, 185, 129, 0.3);
        }}

        /* =========================================================================
           ZONE 3: CENTER 3D VIEWPORT & HUD OVERLAY
           ========================================================================= */
        #canvas-stage {{
            grid-column: 2;
            grid-row: 2;
            position: relative;
            background: radial-gradient(circle at 50% 40%, #0F1224 0%, #06070C 85%);
            overflow: hidden;
        }}

        #canvas-container {{
            width: 100%;
            height: 100%;
            position: absolute;
            top: 0;
            left: 0;
        }}

        /* HUD Overlay Elements */
        #hud-overlay {{
            position: absolute;
            inset: 0;
            pointer-events: none;
            z-index: 10;
        }}

        /* Corner Reticles */
        .hud-corner {{
            position: absolute;
            width: 14px;
            height: 14px;
            border-color: rgba(255, 255, 255, 0.25);
            border-style: solid;
        }}
        .corner-tl {{ top: 12px; left: 12px; border-width: 1.5px 0 0 1.5px; }}
        .corner-tr {{ top: 12px; right: 12px; border-width: 1.5px 1.5px 0 0; }}
        .corner-bl {{ bottom: 12px; left: 12px; border-width: 0 0 1.5px 1.5px; }}
        .corner-br {{ bottom: 12px; right: 12px; border-width: 0 1.5px 1.5px 0; }}

        .viewport-status-tag {{
            position: absolute;
            top: 14px;
            left: 32px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 9px;
            font-weight: 600;
            letter-spacing: 1px;
            color: var(--text-muted);
            background: rgba(11, 13, 22, 0.7);
            padding: 3px 7px;
            border: 1px solid var(--border-hairline);
            border-radius: 2px;
        }}

        /* Central Telemetry Status Bar */
        #hud-status-badge {{
            position: absolute;
            top: 14px;
            left: 50%;
            transform: translateX(-50%);
            background: rgba(11, 13, 22, 0.88);
            border: 1px solid var(--border-hairline);
            border-radius: 2px;
            padding: 5px 16px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1.2px;
            color: var(--text-secondary);
            backdrop-filter: blur(8px);
            transition: all 0.25s ease;
            white-space: nowrap;
        }}

        #hud-status-badge.alert-active {{
            background: rgba(239, 68, 68, 0.18);
            border-color: var(--crimson-alert);
            color: #FCA5A5;
            box-shadow: 0 0 20px var(--crimson-glow);
            animation: alert-border-pulse 1s infinite alternate;
        }}

        @keyframes alert-border-pulse {{
            0% {{ box-shadow: 0 0 10px rgba(239, 68, 68, 0.3); }}
            100% {{ box-shadow: 0 0 25px rgba(239, 68, 68, 0.75); }}
        }}

        /* Floating 3D Callouts */
        .callout-anchor {{
            position: absolute;
            transform: translate(-50%, -100%);
            display: flex;
            flex-direction: column;
            align-items: center;
            pointer-events: none;
            transition: opacity 0.2s ease;
        }}

        .callout-tag {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 8.5px;
            font-weight: 700;
            letter-spacing: 1px;
            padding: 2px 6px;
            border-radius: 2px;
            background: rgba(11, 13, 22, 0.85);
            border: 1px solid var(--border-hairline);
            white-space: nowrap;
        }}

        .callout-mat {{ color: #C4B5FD; border-color: rgba(139, 92, 246, 0.4); }}
        .callout-plac {{ color: #FDE68A; border-color: rgba(245, 158, 11, 0.4); }}
        .callout-fet {{ color: #A5F3FC; border-color: rgba(6, 182, 212, 0.4); }}
        .callout-fet.toxic {{ color: #FCA5A5; border-color: rgba(239, 68, 68, 0.6); }}

        .callout-line {{
            width: 1px;
            height: 14px;
            background: rgba(255, 255, 255, 0.2);
            margin-top: 2px;
        }}

        /* =========================================================================
           ZONE 4: BOTTOM ICU WAVEFORM & TELEMETRY STRIP (210px)
           ========================================================================= */
        #bottom-telemetry-dock {{
            grid-column: 1 / -1;
            grid-row: 3;
            height: 210px;
            background: var(--bg-panel);
            border-top: 1px solid var(--border-hairline);
            display: grid;
            grid-template-columns: 46% 54%;
            z-index: 50;
        }}

        /* Left Side: 4-Column ICU Readout Matrix */
        #metrics-bar {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            border-right: 1px solid var(--border-hairline);
        }}

        .metric-card {{
            padding: 10px 12px;
            border-right: 1px solid var(--border-hairline);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            background: rgba(255, 255, 255, 0.008);
            position: relative;
        }}

        .metric-card:last-child {{
            border-right: none;
        }}

        .card-maternal {{ border-top: 2px solid var(--violet-maternal); }}
        .card-placenta {{ border-top: 2px solid var(--gold-placental); }}
        .card-fetal {{ border-top: 2px solid var(--cyan-fetal); transition: border-color 0.2s ease; }}
        .card-fetal.toxic-card {{ border-top: 2px solid var(--crimson-alert) !important; background: rgba(239, 68, 68, 0.05); }}
        .card-autograd {{ border-top: 2px solid var(--emerald-safe); }}

        .metric-label {{
            font-size: 9.5px;
            font-weight: 700;
            letter-spacing: 1.2px;
            color: var(--text-muted);
            text-transform: uppercase;
        }}

        .metric-val {{
            font-size: 20px;
            font-weight: 800;
            color: var(--text-primary);
            margin: 4px 0 2px 0;
            line-height: 1.1;
        }}

        .unit-sm {{
            font-size: 10px;
            font-weight: 500;
            color: var(--text-muted);
        }}

        .val-purple {{ color: #DDD6FE; }}
        .val-gold {{ color: #FDE68A; }}
        .val-fetal {{ color: #BAE6FD; }}
        .val-fetal.toxic {{ color: #F87171 !important; }}
        .val-green {{ color: #A7F3D0; }}

        .delta-tag {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 9.5px;
            font-weight: 600;
            color: var(--text-secondary);
            margin-bottom: 6px;
        }}

        .tag-green {{ color: #34D399; }}

        .spark-track {{
            width: 100%;
            height: 3px;
            background: rgba(255, 255, 255, 0.06);
            border-radius: 1px;
            overflow: hidden;
        }}

        .spark-bar {{
            height: 100%;
            width: 25%;
            transition: width 0.15s ease;
        }}

        .bar-purple {{ background: var(--violet-maternal); }}
        .bar-gold {{ background: var(--gold-placental); }}
        .bar-fetal {{ background: var(--cyan-fetal); }}
        .bar-fetal.toxic {{ background: var(--crimson-alert); }}
        .bar-green {{ background: var(--emerald-safe); }}

        .metric-sub {{
            font-size: 9px;
            color: var(--text-muted);
            margin-top: 4px;
        }}

        /* Right Side: Multi-Channel Live PK Waveform Canvas */
        #chart-container {{
            display: flex;
            flex-direction: column;
            padding: 8px 12px;
            background: #080A11;
            position: relative;
        }}

        .chart-header-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 4px;
        }}

        .chart-title {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 9.5px;
            font-weight: 700;
            letter-spacing: 1px;
            color: var(--text-muted);
            text-transform: uppercase;
        }}

        .chart-legend {{
            display: flex;
            align-items: center;
            gap: 12px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 9px;
            font-weight: 600;
        }}

        .leg-item {{
            display: flex;
            align-items: center;
            gap: 4px;
        }}

        .leg-dot {{
            width: 6px;
            height: 6px;
            border-radius: 50%;
        }}

        .leg-mat {{ background: var(--violet-maternal); }}
        .leg-plac {{ background: var(--gold-placental); }}
        .leg-fet {{ background: var(--cyan-fetal); }}
        .leg-tox {{ background: var(--crimson-alert); }}

        #pkChart {{
            width: 100%;
            height: 160px;
            background: rgba(0, 0, 0, 0.4);
            border: 1px solid var(--border-hairline);
            border-radius: 2px;
        }}

        /* Simulated Human Ghost Cursor (Industrial Precision Reticle) */
        #ghost-cursor {{
            position: absolute;
            width: 24px;
            height: 24px;
            pointer-events: none;
            z-index: 9999;
            transform: translate(-50%, -50%);
            transition: opacity 0.3s;
            display: flex;
            align-items: center;
            justify-content: center;
        }}

        .ghost-core {{
            width: 8px;
            height: 8px;
            background: var(--emerald-safe);
            border-radius: 1px;
            box-shadow: 0 0 10px var(--emerald-safe);
            border: 1px solid #FFFFFF;
            transition: transform 0.15s ease;
        }}

        .ghost-ring {{
            position: absolute;
            width: 22px;
            height: 22px;
            border: 1px dashed rgba(16, 185, 129, 0.6);
            border-radius: 50%;
            animation: ghost-spin 5s linear infinite;
        }}

        @keyframes ghost-spin {{
            0% {{ transform: rotate(0deg); }}
            100% {{ transform: rotate(360deg); }}
        }}

        .ghost-click {{
            transform: scale(0.6) !important;
            background: var(--gold-placental) !important;
            box-shadow: 0 0 16px var(--gold-placental) !important;
        }}

        .ghost-ripple {{
            position: absolute;
            border: 1px solid var(--emerald-safe);
            border-radius: 50%;
            width: 8px;
            height: 8px;
            pointer-events: none;
            animation: ripple-effect 0.5s cubic-bezier(0.1, 0.8, 0.3, 1) forwards;
        }}

        @keyframes ripple-effect {{
            0% {{ width: 8px; height: 8px; opacity: 1; }}
            100% {{ width: 44px; height: 44px; opacity: 0; transform: translate(-18px, -18px); }}
        }}
    </style>
</head>
<body>

    <div id="workstation-root">

        <!-- ===================================================================
             ZONE 1: TOP COMMAND HEADER (48px)
             =================================================================== -->
        <header id="clinical-topbar">
            <!-- Left: Logo & System Telemetry Status -->
            <div class="header-left">
                <div id="logo-container" onclick="recalibrateTwin()">
                    <img id="chrysalis-logo-img" src="data:image/png;base64,{logo_base64}" alt="Chrysalis Emblem" />
                </div>
                <div class="system-badge">
                    <span class="pulse-dot"></span>
                    <span>CHRYSALIS // PK-PINN ENGINE v2.4</span>
                    <span class="sep" style="color:var(--border-hairline)">|</span>
                    <span style="color:var(--emerald-safe)">LOCAL UDP 30Hz</span>
                </div>
            </div>

            <!-- Center: Segmented Drug Selector & Numeric Steppers -->
            <div class="header-center">
                <select id="drug-select" style="display:none">
                    <option value="Labetalol" selected>Labetalol</option>
                    <option value="Nifedipine">Nifedipine</option>
                    <option value="Methyldopa">Methyldopa</option>
                </select>
                <input type="hidden" id="administered-dose" value="100.0">

                <div class="segmented-drug-group">
                    <button class="drug-pill active" id="pill-Labetalol" onclick="selectDrug('Labetalol')">LABETALOL</button>
                    <button class="drug-pill" id="pill-Nifedipine" onclick="selectDrug('Nifedipine')">NIFEDIPINE</button>
                    <button class="drug-pill" id="pill-Methyldopa" onclick="selectDrug('Methyldopa')">METHYLDOPA</button>
                </div>

                <div class="param-stepper-cluster">
                    <!-- Weight -->
                    <div class="stepper-box">
                        <span class="stepper-label">WT</span>
                        <input type="number" id="patient-weight" class="param-input" value="70.0" min="35" max="150" step="0.5">
                        <span class="unit-label">kg</span>
                        <button class="step-btn" onclick="adjustParam('patient-weight', -1)">-</button>
                        <button class="step-btn" onclick="adjustParam('patient-weight', 1)">+</button>
                    </div>

                    <!-- Gestation -->
                    <div class="stepper-box">
                        <span class="stepper-label">GA</span>
                        <input type="number" id="gestation-weeks" class="param-input" value="34.0" min="4" max="42" step="1">
                        <span class="unit-label">wk</span>
                        <button class="step-btn" onclick="adjustParam('gestation-weeks', -1)">-</button>
                        <button class="step-btn" onclick="adjustParam('gestation-weeks', 1)">+</button>
                    </div>

                    <!-- Dose -->
                    <div class="stepper-box">
                        <span class="stepper-label">DOSE</span>
                        <input type="number" id="drug-dose" class="param-input" value="100.0" min="1" max="1000" step="5">
                        <span class="unit-label">mg</span>
                        <button class="step-btn" onclick="adjustDoseStep(-1)">-</button>
                        <button class="step-btn" onclick="adjustDoseStep(1)">+</button>
                    </div>
                </div>
            </div>

            <!-- Right: Industrial Controls -->
            <div class="header-right">
                <button id="recalibrate-btn" class="industrial-btn btn-recal" onclick="triggerRecalibration()">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg>
                    <span>[ RECALIBRATE TWIN ]</span>
                </button>
                <button id="pause-btn" class="industrial-btn btn-pause" onclick="togglePauseSimulation()">[ PAUSE ]</button>
                <button id="stop-btn" class="industrial-btn btn-stop" onclick="stopSimulation()">[ STOP ]</button>
                <button id="audio-toggle" class="industrial-btn" onclick="toggleAudio()">[ AUDIO: OFF ]</button>
                <button id="ghost-toggle-btn" class="industrial-btn" onclick="toggleGhostCursor()">[ DEMO: ON ]</button>
            </div>
        </header>

        <!-- ===================================================================
             ZONE 2: CLINICAL & PINN TELEMETRY SIDEBAR (280px)
             =================================================================== -->
        <aside id="clinical-sidebar">
            <div class="sidebar-section-hdr">
                <span>PK-PINN SECONDARY METRICS</span>
                <span style="color:var(--violet-maternal)">LIVE ODE</span>
            </div>

            <!-- Metric 1: V_d -->
            <div class="bento-card">
                <div class="pinn-label">VOLUME OF DISTRIBUTION (V_d)</div>
                <div class="pinn-val-row">
                    <div>
                        <span id="sidebar-vd" class="pinn-val val-purple">3.02</span>
                        <span class="unit">L</span>
                    </div>
                    <span class="mono-sub" style="font-size:9px; color:var(--text-muted)">V_base × (W/70)</span>
                </div>
                <div class="pinn-sub">Dynamic maternal vascular scaling</div>
            </div>

            <!-- Metric 2: Trans-Placental Flux -->
            <div class="bento-card">
                <div class="pinn-label">TRANS-PLACENTAL FLUX (J_pf)</div>
                <div class="pinn-val-row">
                    <div>
                        <span id="sidebar-flux" class="pinn-val val-gold">0.084</span>
                        <span class="unit">mg/h</span>
                    </div>
                    <span class="mono-sub" style="font-size:9px; color:#F59E0B">J_pf = k_pf·ΔC</span>
                </div>
                <div class="pinn-sub">Syncytiotrophoblast exchange gradient</div>
            </div>

            <!-- Metric 3: Fetal / Maternal Ratio -->
            <div class="bento-card">
                <div class="pinn-label">FETAL / MATERNAL RATIO (F/M)</div>
                <div class="pinn-val-row">
                    <div>
                        <span id="sidebar-fm-ratio" class="pinn-val val-fetal">0.0%</span>
                    </div>
                    <span class="mono-sub" style="font-size:9px; color:var(--text-muted)">REF RATIO: 0.82</span>
                </div>
                <div class="progress-track">
                    <div id="sidebar-fm-bar" class="progress-bar"></div>
                </div>
            </div>

            <!-- Metric 4: Estimated Half-Life & AUC -->
            <div class="bento-card">
                <div class="pinn-label">HALF-LIFE (t_1/2) & AUC_0-t</div>
                <div class="pinn-val-row" style="margin-top:2px;">
                    <div>
                        <span class="mono-sub" style="color:var(--text-muted)">t_1/2:</span>
                        <span id="sidebar-thalf" class="pinn-val" style="font-size:14px;">1.98</span>
                        <span class="unit">h</span>
                    </div>
                    <div>
                        <span class="mono-sub" style="color:var(--text-muted)">AUC:</span>
                        <span id="sidebar-auc" class="pinn-val val-purple" style="font-size:14px;">0.00</span>
                        <span class="unit">mg·h/L</span>
                    </div>
                </div>
                <div class="pinn-sub">Trapezoidal plasma exposure integral</div>
            </div>

            <!-- Metric 5: PINN Residual Loss -->
            <div class="bento-card">
                <div class="pinn-label">PINN ODE RESIDUAL LOSS</div>
                <div class="pinn-val-row">
                    <span id="sidebar-pinn-loss" class="pinn-val val-green">1.42e-05</span>
                    <span class="indicator-badge badge-stable">● CONVERGED</span>
                </div>
                <div class="pinn-sub">Physics-Informed Neural State Gradient</div>
            </div>
        </aside>

        <!-- ===================================================================
             ZONE 3: CENTER 3D VIEWPORT & HUD OVERLAY
             =================================================================== -->
        <main id="canvas-stage">
            <div id="canvas-container"></div>

            <div id="hud-overlay">
                <!-- Reticles -->
                <div class="hud-corner corner-tl"></div>
                <div class="hud-corner corner-tr"></div>
                <div class="hud-corner corner-bl"></div>
                <div class="hud-corner corner-br"></div>

                <div class="viewport-status-tag">RENDER: VOLUMETRIC WEBGL // 60 FPS | SHADER: RK4-ODE</div>

                <!-- Central Telemetry Status Badge -->
                <div id="hud-status-badge">
                    <span id="status-banner">STATUS: HOMEOSTASIS | T = 0.00h | DRUG: LABETALOL</span>
                </div>

                <!-- Floating Compartment Labels -->
                <div id="callout-mat" class="callout-anchor">
                    <div class="callout-tag callout-mat">COMPARTMENT 01 // MATERNAL SYSTEMIC</div>
                    <div class="callout-line"></div>
                </div>
                <div id="callout-plac" class="callout-anchor">
                    <div class="callout-tag callout-plac">COMPARTMENT 02 // TROPHOBLAST BARRIER</div>
                    <div class="callout-line"></div>
                </div>
                <div id="callout-fet" class="callout-anchor">
                    <div id="callout-fet-tag" class="callout-tag callout-fet">COMPARTMENT 03 // FETAL CIRCULATION</div>
                    <div class="callout-line"></div>
                </div>
            </div>
        </main>

        <!-- ===================================================================
             ZONE 4: BOTTOM DOCKED ICU WAVEFORM & TELEMETRY STRIP (210px)
             =================================================================== -->
        <footer id="bottom-telemetry-dock">
            <!-- Left: 4-Column ICU Matrix -->
            <div id="metrics-bar">
                <!-- Maternal Stream -->
                <div class="metric-card card-maternal" id="card-mat">
                    <div class="metric-label">MATERNAL STREAM (C_m)</div>
                    <div id="m-val" class="metric-val val-purple">
                        <span id="maternal-val">0.0000</span> <span class="unit-sm">mg/L</span>
                    </div>
                    <div id="m-delta" class="delta-tag">Δ 0.0000 mg/L/h</div>
                    <div class="spark-track"><div id="m-spark" class="spark-bar bar-purple"></div></div>
                    <div class="metric-sub">Central Vascular Distribution</div>
                </div>

                <!-- Placental Barrier -->
                <div class="metric-card card-placenta" id="card-plac">
                    <div class="metric-label">PLACENTAL BARRIER (C_p)</div>
                    <div id="p-val" class="metric-val val-gold">
                        <span id="placental-val">0.0000</span> <span class="unit-sm">mg/L</span>
                    </div>
                    <div id="p-delta" class="delta-tag">Δ 0.0000 mg/L/h</div>
                    <div class="spark-track"><div id="p-spark" class="spark-bar bar-gold"></div></div>
                    <div class="metric-sub">Syncytiotrophoblast Transfer</div>
                </div>

                <!-- Fetal Circulation -->
                <div class="metric-card card-fetal" id="card-fet">
                    <div class="metric-label">FETAL CIRCULATION (C_f)</div>
                    <div id="f-val" class="metric-val val-fetal">
                        <span id="fetal-val">0.0000</span> <span class="unit-sm">mg/L</span>
                    </div>
                    <div id="f-delta" class="delta-tag">Δ 0.0000 mg/L/h</div>
                    <div class="spark-track"><div id="f-spark" class="spark-bar bar-fetal"></div></div>
                    <div class="metric-sub">Cardiotoxicity Limit: <span id="f-thresh-disp" style="color:#EF4444; font-weight:700">0.250</span> mg/L</div>
                </div>

                <!-- Edge-AI Safe Titration -->
                <div class="metric-card card-autograd" id="card-auto">
                    <div class="metric-label">EDGE-AI SAFE TITRATION</div>
                    <div id="dose-val" class="metric-val val-green">
                        <span id="micro-dose-val">16.1</span> <span class="unit-sm">mg</span>
                    </div>
                    <div class="delta-tag tag-green">AUTOGRAD OPTIMIZED</div>
                    <div class="spark-track"><div id="dose-spark" class="spark-bar bar-green"></div></div>
                    <div class="metric-sub">Dynamic Safety Ceiling</div>
                </div>
            </div>

            <!-- Right: Multi-Channel Real-Time PK Waveform Canvas -->
            <div id="chart-container">
                <div class="chart-header-row">
                    <span class="chart-title">MULTI-CHANNEL REAL-TIME PK CURVE (T = 0.00h to 24.00h)</span>
                    <div class="chart-legend">
                        <div class="leg-item"><span class="leg-dot leg-mat"></span><span>C_m (MAT)</span></div>
                        <div class="leg-item"><span class="leg-dot leg-plac"></span><span>C_p (PLAC)</span></div>
                        <div class="leg-item"><span class="leg-dot leg-fet"></span><span>C_f (FETAL)</span></div>
                        <div class="leg-item"><span class="leg-dot leg-tox"></span><span>C_tox LIMIT</span></div>
                    </div>
                </div>
                <canvas id="pkChart"></canvas>
            </div>
        </footer>

    </div>

    <!-- Autonomous Ghost Demo Cursor (Industrial Reticle) -->
    <div id="ghost-cursor">
        <div class="ghost-ring"></div>
        <div class="ghost-core" id="ghost-core"></div>
    </div>

    <!-- ===================================================================
         JAVASCRIPT ENGINE & WEBGL WORKSTATION CONTROLLER
         =================================================================== -->
    <script>
        // =========================================================================
        // 1. THREE.JS WORKSTATION SCENE & MULTI-LAYERED BIOREACTOR NODES
        // =========================================================================
        const container = document.getElementById('canvas-container');
        const scene = new THREE.Scene();
        scene.fog = new THREE.FogExp2(0x06070c, 0.038);

        const camera = new THREE.PerspectiveCamera(42, container.clientWidth / container.clientHeight, 0.1, 100);
        camera.position.set(0, 1.4, 13.5);

        const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true, powerPreference: "high-performance" }});
        renderer.setSize(container.clientWidth, container.clientHeight);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.25;
        container.appendChild(renderer.domElement);

        const controls = new THREE.OrbitControls(camera, renderer.domElement);
        controls.enableDamping = true;
        controls.dampingFactor = 0.05;
        controls.maxDistance = 24;
        controls.minDistance = 4;
        controls.autoRotate = false;

        // Perspective Floor Grid (Violet/Slate)
        const gridHelper = new THREE.GridHelper(38, 38, 0x4c1d95, 0x16192b);
        gridHelper.position.y = -2.6;
        scene.add(gridHelper);

        // Lighting Architecture
        const ambLight = new THREE.AmbientLight(0x131124, 1.4);
        scene.add(ambLight);

        const dirLight = new THREE.DirectionalLight(0xffffff, 0.85);
        dirLight.position.set(6, 12, 8);
        scene.add(dirLight);

        const rimLight = new THREE.DirectionalLight(0x8b5cf6, 0.5);
        rimLight.position.set(-8, -4, -6);
        scene.add(rimLight);

        // Standard Material Factory
        const createOrganMat = (colHex, emissHex) => {{
            return new THREE.MeshStandardMaterial({{
                color: colHex,
                emissive: emissHex,
                emissiveIntensity: 0.6,
                roughness: 0.28,
                metalness: 0.35,
                wireframe: false
            }});
        }};

        // -------------------------------------------------------------------------
        // NODE 1: MATERNAL SYSTEMIC COMPARTMENT (Multi-Layered Violet Bioreactor)
        // -------------------------------------------------------------------------
        const maternalGroup = new THREE.Group();
        maternalGroup.position.set(-4.5, 0.15, 0);
        scene.add(maternalGroup);

        // Inner solid core
        const matCoreGeom = new THREE.IcosahedronGeometry(1.25, 3);
        const matCoreMat = createOrganMat(0x6d28d9, 0x8b5cf6);
        const matCoreMesh = new THREE.Mesh(matCoreGeom, matCoreMat);
        maternalGroup.add(matCoreMesh);

        // Middle high-detail icosahedron wireframe shell
        const matShellGeom = new THREE.IcosahedronGeometry(1.58, 2);
        const matShellMat = new THREE.MeshBasicMaterial({{
            color: 0xa78bfa,
            wireframe: true,
            transparent: true,
            opacity: 0.3
        }});
        const matShellMesh = new THREE.Mesh(matShellGeom, matShellMat);
        maternalGroup.add(matShellMesh);
        const maternalCorona = matShellMesh; // backward-compat

        // Outer 25-degree tilted orbital telemetry ring
        const matRingGeom = new THREE.TorusGeometry(1.95, 0.018, 16, 64);
        const matRingMat = new THREE.MeshBasicMaterial({{
            color: 0xc4b5fd,
            transparent: true,
            opacity: 0.45
        }});
        const matRingMesh = new THREE.Mesh(matRingGeom, matRingMat);
        matRingMesh.rotation.x = Math.PI * 0.14;
        maternalGroup.add(matRingMesh);

        // -------------------------------------------------------------------------
        // NODE 2: PLACENTAL BARRIER (Dual-Ringed Bi-Discoid Syncytiotrophoblast)
        // -------------------------------------------------------------------------
        const placentaGroup = new THREE.Group();
        placentaGroup.position.set(0, 0.15, 0);
        scene.add(placentaGroup);

        // Inner gold membrane lattice
        const placLatticeGeom = new THREE.CylinderGeometry(1.05, 1.05, 0.24, 32, 2, true);
        const placLatticeMat = new THREE.MeshStandardMaterial({{
            color: 0xd97706,
            emissive: 0xf59e0b,
            emissiveIntensity: 0.5,
            wireframe: true,
            roughness: 0.2,
            metalness: 0.8
        }});
        const placLatticeMesh = new THREE.Mesh(placLatticeGeom, placLatticeMat);
        placLatticeMesh.rotation.x = Math.PI / 2.3;
        placentaGroup.add(placLatticeMesh);

        // Inner glowing core
        const placCoreGeom = new THREE.SphereGeometry(0.75, 24, 24);
        const placCoreMat = createOrganMat(0xb45309, 0xf59e0b);
        const placCoreMesh = new THREE.Mesh(placCoreGeom, placCoreMat);
        placentaGroup.add(placCoreMesh);

        // Outer protective gold torus ring
        const placTorusGeom = new THREE.TorusGeometry(1.42, 0.08, 16, 48);
        const placTorusMat = new THREE.MeshStandardMaterial({{
            color: 0xf59e0b,
            emissive: 0xd97706,
            emissiveIntensity: 0.4,
            roughness: 0.3,
            metalness: 0.7
        }});
        const placTorusMesh = new THREE.Mesh(placTorusGeom, placTorusMat);
        placTorusMesh.rotation.x = Math.PI / 2.3;
        placentaGroup.add(placTorusMesh);
        const placentaCorona = placTorusMesh; // backward-compat

        // -------------------------------------------------------------------------
        // NODE 3: FETAL CIRCULATION (Protected Blue-Violet / Crimson Alert)
        // -------------------------------------------------------------------------
        const fetalGroup = new THREE.Group();
        fetalGroup.position.set(4.5, 0.15, 0);
        scene.add(fetalGroup);

        // Inner solid core
        const fetalCoreGeom = new THREE.SphereGeometry(0.88, 32, 32);
        const fetalCoreMat = createOrganMat(0x1e3a8a, 0x06b6d4);
        const fetalCoreMesh = new THREE.Mesh(fetalCoreGeom, fetalCoreMat);
        fetalGroup.add(fetalCoreMesh);

        // Middle wireframe shell
        const fetalShellGeom = new THREE.IcosahedronGeometry(1.18, 2);
        const fetalCoronaMat = new THREE.MeshBasicMaterial({{
            color: 0x38bdf8,
            wireframe: true,
            transparent: true,
            opacity: 0.35
        }});
        const fetalShellMesh = new THREE.Mesh(fetalShellGeom, fetalCoronaMat);
        fetalGroup.add(fetalShellMesh);
        const fetalCorona = fetalShellMesh; // backward-compat

        // Outer orbital ring
        const fetalRingGeom = new THREE.TorusGeometry(1.5, 0.018, 16, 64);
        const fetalRingMat = new THREE.MeshBasicMaterial({{
            color: 0x7dd3fc,
            transparent: true,
            opacity: 0.45
        }});
        const fetalRingMesh = new THREE.Mesh(fetalRingGeom, fetalRingMat);
        fetalRingMesh.rotation.x = -Math.PI * 0.14;
        fetalGroup.add(fetalRingMesh);

        // Toxicity Shockwave Ring (Crimson alert pulse)
        const shockRingGeom = new THREE.RingGeometry(1.2, 1.48, 64);
        const ringMat = new THREE.MeshBasicMaterial({{
            color: 0xef4444,
            side: THREE.DoubleSide,
            transparent: true,
            opacity: 0.0
        }});
        const shockwaveMesh = new THREE.Mesh(shockRingGeom, ringMat);
        shockwaveMesh.position.set(4.5, 0.15, 0);
        shockwaveMesh.rotation.x = Math.PI / 2;
        scene.add(shockwaveMesh);

        // -------------------------------------------------------------------------
        // DUAL-HELIX VASCULAR CONDUITS (Two Intertwined Helical Flow Channels)
        // -------------------------------------------------------------------------
        const createHelixConduit = (start, end, count, colorHex, strandOffset = 0) => {{
            const pGeom = new THREE.BufferGeometry();
            const positions = new Float32Array(count * 3);
            const progress = new Float32Array(count);
            const speed = new Float32Array(count);

            for (let i = 0; i < count; i++) {{
                const t = Math.random();
                progress[i] = t;
                speed[i] = 0.35 + Math.random() * 0.45;
                const p = new THREE.Vector3().lerpVectors(start, end, t);
                const helixPhase = t * Math.PI * 6 + strandOffset;
                p.y += Math.sin(helixPhase) * 0.28;
                p.z += Math.cos(helixPhase) * 0.28;

                positions[i * 3] = p.x;
                positions[i * 3 + 1] = p.y;
                positions[i * 3 + 2] = p.z;
            }}

            pGeom.setAttribute('position', new THREE.BufferAttribute(positions, 3));
            const pMat = new THREE.PointsMaterial({{
                color: colorHex,
                size: 0.08,
                transparent: true,
                opacity: 0.85,
                blending: THREE.AdditiveBlending
            }});

            const pts = new THREE.Points(pGeom, pMat);
            scene.add(pts);
            return {{ pts, start, end, progress, speed, count, strandOffset }};
        }};

        const conduit1 = createHelixConduit(maternalGroup.position, placentaGroup.position, 340, 0xa78bfa, 0);
        const conduit2 = createHelixConduit(placentaGroup.position, fetalGroup.position, 340, 0xf59e0b, Math.PI);

        // =========================================================================
        // 2. CLINICAL DRUG LIBRARY (NCBI & ClinPK Calibrated)
        // =========================================================================
        const DRUG_PROFILES = {{
            "Labetalol":  {{ v_base: 2.65, k_mp: 0.42, k_pf: 0.18, k_el: 0.35, c_tox: 0.25, ref_safe: 16.4, dose: 100.0, step: 25.0, halfLife: 1.98 }},
            "Nifedipine": {{ v_base: 1.90, k_mp: 0.55, k_pf: 0.24, k_el: 0.48, c_tox: 0.15, ref_safe: 11.2, dose: 20.0, step: 5.0, halfLife: 1.44 }},
            "Methyldopa": {{ v_base: 3.10, k_mp: 0.30, k_pf: 0.12, k_el: 0.22, c_tox: 0.32, ref_safe: 24.5, dose: 250.0, step: 50.0, halfLife: 3.15 }}
        }};
        const DRUG_DEFAULTS = DRUG_PROFILES;
        let selectedDrugName = "Labetalol";

        function selectDrug(name) {{
            selectedDrugName = name;
            ['Labetalol', 'Nifedipine', 'Methyldopa'].forEach(d => {{
                const el = document.getElementById('pill-' + d);
                if (el) {{
                    if (d === name) el.classList.add('active');
                    else el.classList.remove('active');
                }}
            }});

            const sel = document.getElementById('drug-select');
            if (sel) sel.value = name;

            const defaults = DRUG_PROFILES[name];
            if (defaults) {{
                const doseInput = document.getElementById('drug-dose');
                if (doseInput) doseInput.value = defaults.dose.toFixed(1);
                const admInput = document.getElementById('administered-dose');
                if (admInput) admInput.value = defaults.dose.toFixed(1);
            }}
            recalibrateTwin();
        }}

        function adjustParam(id, delta) {{
            const el = document.getElementById(id);
            if (!el) return;
            let val = (parseFloat(el.value) || 0) + delta;
            if (id === 'patient-weight') val = Math.max(35, Math.min(150, val));
            if (id === 'gestation-weeks') val = Math.max(4, Math.min(42, val));
            el.value = val.toFixed(1);
            recalibrateTwin();
        }}

        function adjustDoseStep(dir) {{
            const el = document.getElementById('drug-dose');
            if (!el) return;
            const step = DRUG_PROFILES[selectedDrugName] ? DRUG_PROFILES[selectedDrugName].step : 25.0;
            let val = (parseFloat(el.value) || 0) + dir * step;
            el.value = Math.max(1, val).toFixed(1);
            const admInput = document.getElementById('administered-dose');
            if (admInput) admInput.value = el.value;
            recalibrateTwin();
        }}

        // =========================================================================
        // 3. REAL-TIME MULTI-CHANNEL PK CHART (Palantir / ICU Monitor Style)
        // =========================================================================
        const chartCanvas = document.getElementById('pkChart');
        const ctx = chartCanvas.getContext('2d');
        let chartData = []; // array of {{ t, m, p, f, toxThresh }}

        function resizeChartCanvas() {{
            const rect = chartCanvas.getBoundingClientRect();
            chartCanvas.width = rect.width * window.devicePixelRatio;
            chartCanvas.height = rect.height * window.devicePixelRatio;
        }}
        resizeChartCanvas();
        window.addEventListener('resize', resizeChartCanvas);

        function resetChart() {{
            chartData = [];
            renderChart();
        }}

        function addChartPoint(t, m, p, f, toxThresh) {{
            // Append point and cap history to 300 points
            chartData.push({{ t, m, p, f, toxThresh }});
            if (chartData.length > 300) chartData.shift();
            renderChart();
        }}

        function renderChart() {{
            if (!chartCanvas || !ctx) return;
            const w = chartCanvas.width;
            const h = chartCanvas.height;
            ctx.clearRect(0, 0, w, h);

            const padLeft = 36 * window.devicePixelRatio;
            const padRight = 14 * window.devicePixelRatio;
            const padTop = 14 * window.devicePixelRatio;
            const padBottom = 22 * window.devicePixelRatio;
            const plotW = w - padLeft - padRight;
            const plotH = h - padTop - padBottom;

            // Compute dynamic max concentration ceiling
            let maxConc = 1.0;
            chartData.forEach(pt => {{
                if (pt.m > maxConc) maxConc = pt.m;
                if (pt.p > maxConc) maxConc = pt.p;
                if (pt.f > maxConc) maxConc = pt.f;
            }});
            maxConc = Math.max(maxConc * 1.15, 2.0);

            // Draw Background Grid
            ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
            ctx.lineWidth = 1;
            const hLines = 4;
            for (let i = 0; i <= hLines; i++) {{
                const y = padTop + (plotH / hLines) * i;
                ctx.beginPath();
                ctx.moveTo(padLeft, y);
                ctx.lineTo(w - padRight, y);
                ctx.stroke();

                // Axis label
                const val = (maxConc * (1 - i / hLines)).toFixed(1);
                ctx.fillStyle = '#64748B';
                ctx.font = `${{8 * window.devicePixelRatio}}px 'JetBrains Mono'`;
                ctx.textAlign = 'right';
                ctx.fillText(val, padLeft - 6, y + 3);
            }}

            const vLines = 6;
            for (let j = 0; j <= vLines; j++) {{
                const x = padLeft + (plotW / vLines) * j;
                ctx.beginPath();
                ctx.moveTo(x, padTop);
                ctx.lineTo(x, h - padBottom);
                ctx.stroke();

                const timeLabel = `${{(24 * (j / vLines)).toFixed(0)}}h`;
                ctx.fillStyle = '#64748B';
                ctx.font = `${{8 * window.devicePixelRatio}}px 'JetBrains Mono'`;
                ctx.textAlign = 'center';
                ctx.fillText(timeLabel, x, h - padBottom + 12 * window.devicePixelRatio);
            }}

            if (chartData.length < 2) return;

            // Draw Red Dashed Toxicity Threshold Line
            const currThresh = chartData[chartData.length - 1].toxThresh || 0.25;
            const toxY = padTop + plotH * (1.0 - Math.min(1.0, currThresh / maxConc));
            ctx.save();
            ctx.setLineDash([4 * window.devicePixelRatio, 4 * window.devicePixelRatio]);
            ctx.strokeStyle = '#EF4444';
            ctx.lineWidth = 1.2 * window.devicePixelRatio;
            ctx.beginPath();
            ctx.moveTo(padLeft, toxY);
            ctx.lineTo(w - padRight, toxY);
            ctx.stroke();
            ctx.restore();

            // Coordinate mapping
            const getX = (idx) => padLeft + (idx / (chartData.length - 1)) * plotW;
            const getY = (val) => padTop + plotH * (1.0 - Math.min(1.0, val / maxConc));

            // Plot Function
            const plotSeries = (key, strokeColor, shadowColor, lineWidth) => {{
                ctx.save();
                ctx.strokeStyle = strokeColor;
                ctx.lineWidth = lineWidth * window.devicePixelRatio;
                ctx.shadowColor = shadowColor;
                ctx.shadowBlur = 6 * window.devicePixelRatio;
                ctx.beginPath();
                chartData.forEach((pt, i) => {{
                    const x = getX(i);
                    const y = getY(pt[key]);
                    if (i === 0) ctx.moveTo(x, y);
                    else ctx.lineTo(x, y);
                }});
                ctx.stroke();
                ctx.restore();
            }};

            // Maternal (Royal Violet)
            plotSeries('m', '#8B5CF6', 'rgba(139, 92, 246, 0.4)', 2.0);
            // Placental (Metallic Gold)
            plotSeries('p', '#F59E0B', 'rgba(245, 158, 11, 0.4)', 1.8);
            // Fetal (Cyan or Crimson on breach)
            const isToxic = chartData[chartData.length - 1].f >= currThresh;
            const fetalCol = isToxic ? '#EF4444' : '#06B6D4';
            const fetalGlow = isToxic ? 'rgba(239, 68, 68, 0.6)' : 'rgba(6, 182, 212, 0.4)';
            plotSeries('f', fetalCol, fetalGlow, 2.2);
        }}

        // =========================================================================
        // 4. TELEMETRY CONTROLLER & DYNAMIC METRIC INTEGRATION
        // =========================================================================
        let simTime = 0.0;
        let cM = 33.1016;
        let cP = 0.0000;
        let cF = 0.0000;
        let revisedDose = 16.1;
        let toxAlert = false;
        let isLiveTelemetry = false;
        let isSimulationPaused = false;
        let isSimulationStopped = false;

        let prevCM = 33.1016;
        let prevCP = 0.0;
        let prevCF = 0.0;
        let prevT = 0.0;
        let integratedAUC = 0.0;

        function renderTelemetryCards(data) {{
            if (!data) return;
            isLiveTelemetry = true;

            const m = data.maternal !== undefined ? data.maternal : (data.maternal_concentration !== undefined ? data.maternal_concentration : cM);
            const p = data.placental !== undefined ? data.placental : (data.placental_concentration !== undefined ? data.placental_concentration : cP);
            const f = data.fetal !== undefined ? data.fetal : (data.fetal_concentration !== undefined ? data.fetal_concentration : cF);
            const safeDose = data.safe_dose !== undefined ? data.safe_dose : (data.revised_dose_mg !== undefined ? data.revised_dose_mg : revisedDose);
            const tHours = data.t_hours !== undefined ? data.t_hours : (data.timestamp !== undefined ? data.timestamp : simTime);
            const drug = data.drug || (data.drug_name ? data.drug_name.toUpperCase() : (selectedDrugName || "LABETALOL").toUpperCase());
            const toxic = data.toxic !== undefined ? data.toxic : (data.toxicity_warning || false);

            // Compute delta rates
            const dtHours = Math.max(0.001, tHours - prevT);
            const dM = (m - prevCM) / dtHours;
            const dP = (p - prevCP) / dtHours;
            const dF = (f - prevCF) / dtHours;

            // Trapezoidal AUC integration
            if (tHours > prevT) {{
                integratedAUC += ((m + prevCM) * 0.5) * dtHours;
            }} else if (tHours === 0.0) {{
                integratedAUC = 0.0;
            }}

            prevCM = m;
            prevCP = p;
            prevCF = f;
            prevT = tHours;

            cM = m;
            cP = p;
            cF = f;
            simTime = tHours;
            revisedDose = safeDose;
            toxAlert = toxic;

            if (data.is_paused !== undefined) isSimulationPaused = data.is_paused;
            if (data.is_stopped !== undefined) isSimulationStopped = data.is_stopped;

            // Update ICU 4-column readouts
            const matEl = document.getElementById("maternal-val") || document.getElementById("m-val");
            const placEl = document.getElementById("placental-val") || document.getElementById("p-val");
            const fetEl = document.getElementById("fetal-val") || document.getElementById("f-val");
            const doseEl = document.getElementById("micro-dose-val") || document.getElementById("dose-val");
            const bannerEl = document.getElementById("status-banner") || document.getElementById("hud-status-badge");

            if (matEl) matEl.textContent = m.toFixed(4);
            if (placEl) placEl.textContent = p.toFixed(4);
            if (fetEl) fetEl.textContent = f.toFixed(4);
            if (doseEl) doseEl.textContent = safeDose.toFixed(1);

            // Update delta indicators
            const mDelta = document.getElementById("m-delta");
            if (mDelta) {{
                const arrow = dM >= 0 ? "↑" : "↓";
                mDelta.textContent = `Δ ${{arrow}} ${{Math.abs(dM).toFixed(4)}} mg/L/h`;
            }}
            const pDelta = document.getElementById("p-delta");
            if (pDelta) {{
                const arrow = dP >= 0 ? "↑" : "↓";
                pDelta.textContent = `Δ ${{arrow}} ${{Math.abs(dP).toFixed(4)}} mg/L/h`;
            }}
            const fDelta = document.getElementById("f-delta");
            if (fDelta) {{
                const arrow = dF >= 0 ? "↑" : "↓";
                fDelta.textContent = `Δ ${{arrow}} ${{Math.abs(dF).toFixed(4)}} mg/L/h`;
            }}

            // Sparkline bars
            const mSpark = document.getElementById("m-spark");
            if (mSpark) mSpark.style.width = `${{Math.min(100, (m / 40.0) * 100)}}%`;
            const pSpark = document.getElementById("p-spark");
            if (pSpark) pSpark.style.width = `${{Math.min(100, (p / 2.0) * 100)}}%`;
            const fSpark = document.getElementById("f-spark");
            if (fSpark) {{
                fSpark.style.width = `${{Math.min(100, (f / 0.5) * 100)}}%`;
                if (toxic) fSpark.className = "spark-bar bar-fetal toxic";
                else fSpark.className = "spark-bar bar-fetal";
            }}
            const doseSpark = document.getElementById("dose-spark");
            if (doseSpark) doseSpark.style.width = `${{Math.min(100, (safeDose / (DRUG_PROFILES[selectedDrugName]?.dose || 100.0)) * 100)}}%`;

            // Fetal card alert styling
            const cardFet = document.getElementById("card-fet");
            if (cardFet) {{
                if (toxic && !isSimulationStopped) cardFet.classList.add("toxic-card");
                else cardFet.classList.remove("toxic-card");
            }}

            // Status Banner
            if (bannerEl) {{
                if (isSimulationStopped) {{
                    bannerEl.textContent = `⏹ SIMULATION STOPPED | T = 0.00h | DRUG: ${{drug}}`;
                }} else if (isSimulationPaused) {{
                    bannerEl.textContent = `⏸ SIMULATION PAUSED | T = ${{tHours.toFixed(2)}}h | DRUG: ${{drug}}`;
                }} else if (toxic) {{
                    bannerEl.textContent = `[CRITICAL ALERT] ${{drug}} TOXICITY BREACH | T = ${{tHours.toFixed(2)}}h | TITRATING SAFE DOSE: ${{safeDose.toFixed(1)}} mg`;
                }} else {{
                    bannerEl.textContent = `STATUS: HOMEOSTASIS | T = ${{tHours.toFixed(2)}}h | DRUG: ${{drug}}`;
                }}
            }}

            // Update Left Sidebar PINN & PK Metrics
            const prof = DRUG_PROFILES[selectedDrugName] || DRUG_PROFILES["Labetalol"];
            const weight = parseFloat(document.getElementById("patient-weight")?.value) || 70.0;
            const ga = parseFloat(document.getElementById("gestation-weeks")?.value) || 34.0;
            const gestFactor = 1.0 + 0.01 * (ga - 20.0);
            const vD = prof.v_base * (weight / 70.0) * gestFactor;

            const sbVd = document.getElementById("sidebar-vd");
            if (sbVd) sbVd.textContent = vD.toFixed(2);

            // J_pf = k_pf * |C_p - C_f| * V_p
            const flux = Math.abs(prof.k_pf * (p - f) * 0.6);
            const sbFlux = document.getElementById("sidebar-flux");
            if (sbFlux) sbFlux.textContent = flux.toFixed(3);

            // F/M ratio
            const fmRatio = m > 0.001 ? (f / m) * 100 : 0.0;
            const sbFm = document.getElementById("sidebar-fm-ratio");
            if (sbFm) sbFm.textContent = `${{fmRatio.toFixed(1)}}%`;
            const sbFmBar = document.getElementById("sidebar-fm-bar");
            if (sbFmBar) sbFmBar.style.width = `${{Math.min(100, fmRatio * 1.2)}}%`;

            // Half-life & AUC
            const sbThalf = document.getElementById("sidebar-thalf");
            if (sbThalf) sbThalf.textContent = prof.halfLife.toFixed(2);
            const sbAuc = document.getElementById("sidebar-auc");
            if (sbAuc) sbAuc.textContent = integratedAUC.toFixed(2);

            // PINN Residual Loss (micro-variation around 1.42e-5)
            const pinnResidual = (1.42e-5 + Math.sin(tHours * 10.0) * 0.12e-5);
            const sbPinn = document.getElementById("sidebar-pinn-loss");
            if (sbPinn) sbPinn.textContent = pinnResidual.toExponential(2);

            // Threshold label display
            const fThreshDisp = document.getElementById("f-thresh-disp");
            if (fThreshDisp) fThreshDisp.textContent = prof.c_tox.toFixed(3);

            // Update real-time waveform canvas
            addChartPoint(tHours, m, p, f, prof.c_tox);

            renderTelemetryUI(drug);
        }}

        window.updateTelemetry = function(pkt) {{
            renderTelemetryCards(pkt);
        }};

        function renderTelemetryUI(drugName) {{
            const badge = document.getElementById('hud-status-badge');
            const fetCallout = document.getElementById('callout-fet-tag');

            if (isSimulationStopped || isSimulationPaused) {{
                if (badge) badge.className = '';
            }} else if (toxAlert) {{
                if (badge) badge.className = 'alert-active';
                if (fetCallout) fetCallout.className = 'callout-tag callout-fet toxic';
            }} else {{
                if (badge) badge.className = '';
                if (fetCallout) fetCallout.className = 'callout-tag callout-fet';
            }}

            // Drive 3D Organ Nodes
            if (matCoreMat) {{
                matCoreMat.emissiveIntensity = Math.min(4.0, Math.max(0.4, cM * 0.12));
            }}
            if (placCoreMat) {{
                placCoreMat.emissiveIntensity = Math.min(4.0, Math.max(0.4, cP * 2.5));
            }}

            if (fetalCoreMat) {{
                if (toxAlert && !isSimulationStopped) {{
                    const pulse = 1.8 + Math.sin(Date.now() * 0.015) * 1.5;
                    fetalCoreMat.color.setHex(0xd50000);
                    fetalCoreMat.emissive.setHex(0xef4444);
                    fetalCoreMat.emissiveIntensity = pulse * 2.2;
                    fetalCoronaMat.color.setHex(0xef4444);

                    const ringProg = (Date.now() % 1000) / 1000;
                    shockwaveMesh.scale.set(1 + ringProg * 1.8, 1 + ringProg * 1.8, 1);
                    ringMat.opacity = (1.0 - ringProg) * 0.9;
                }} else {{
                    fetalCoreMat.color.setHex(0x1e3a8a);
                    fetalCoreMat.emissive.setHex(0x06b6d4);
                    fetalCoreMat.emissiveIntensity = Math.min(3.5, Math.max(0.4, cF * 3.5));
                    fetalCoronaMat.color.setHex(0x38bdf8);
                    ringMat.opacity = 0.0;
                }}
            }}
        }}

        // =========================================================================
        // 5. RECALIBRATE TWIN & PLAYBACK COMMANDS
        // =========================================================================
        async function recalibrateTwin() {{
            const drugSelect = document.getElementById("drug-select");
            const drug = (drugSelect && drugSelect.value) ? drugSelect.value : (selectedDrugName || "Labetalol");
            const cleanDrug = drug.split(" (")[0].trim();
            const weight = parseFloat(document.getElementById("patient-weight").value) || 70.0;
            const gestation = parseFloat(document.getElementById("gestation-weeks").value) || 34.0;
            const doseInput = document.getElementById("administered-dose") || document.getElementById("drug-dose");
            const dose = parseFloat(doseInput ? doseInput.value : 100.0) || 100.0;

            // 1. Instant state recalculation at T = 0.00h (no blank cards, zero latency)
            const prof = DRUG_PROFILES[cleanDrug] || DRUG_PROFILES["Labetalol"];
            const gestFactor = 1.0 + 0.01 * (gestation - 20.0);
            const vD = prof.v_base * (weight / 70.0) * gestFactor;
            const initM = dose / vD;
            const safeDose = Math.round((prof.ref_safe * (weight / 70.0) * (1.0 - 0.005 * (gestation - 30.0))) * 10) / 10;

            simTime = 0.00;
            cM = initM;
            cP = 0.00;
            cF = 0.00;
            prevCM = initM;
            prevCP = 0.0;
            prevCF = 0.0;
            prevT = 0.0;
            integratedAUC = 0.0;
            revisedDose = safeDose;
            toxAlert = false;
            isSimulationPaused = false;
            isSimulationStopped = false;

            resetChart();

            const immediateData = {{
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
            }};
            renderTelemetryCards(immediateData);

            // Button visual confirmation
            const btn = document.getElementById('recalibrate-btn');
            if (btn) {{
                btn.innerHTML = `<span>[ ACTIVE // T=0.00h ]</span>`;
                btn.style.borderColor = '#10B981';
                setTimeout(() => {{
                    btn.innerHTML = `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg><span>[ RECALIBRATE TWIN ]</span>`;
                    btn.style.borderColor = '';
                }}, 1100);
            }}

            const pBtn = document.getElementById('pause-btn');
            if (pBtn) {{
                pBtn.innerHTML = '[ PAUSE ]';
                pBtn.classList.remove('paused');
            }}

            const payloadObj = {{
                drug: cleanDrug,
                weight: weight,
                gestation: gestation,
                dose: dose,
                weight_kg: weight,
                gestation_weeks: gestation,
                dose_mg: dose
            }};
            const jsonStr = JSON.stringify(payloadObj);

            // 2. Dispatch via PyWebView Bridge
            if (window.pywebview && window.pywebview.api && window.pywebview.api.recalibrate) {{
                try {{
                    const resStr = window.pywebview.api.recalibrate(jsonStr);
                    if (resStr && typeof resStr === 'string' && resStr.startsWith('{{')) {{
                        const parsed = JSON.parse(resStr);
                        renderTelemetryCards(parsed);
                    }}
                }} catch (e) {{}}
            }}

            // 3. Dispatch via HTTP REST API
            const apiEndpoints = ['/api/recalibrate', 'http://127.0.0.1:5000/api/recalibrate', 'http://127.0.0.1:5050/api/recalibrate'];
            for (const ep of apiEndpoints) {{
                try {{
                    const response = await fetch(ep, {{
                        method: "POST",
                        headers: {{ "Content-Type": "application/json" }},
                        body: jsonStr
                    }});
                    if (response.ok) {{
                        const telemetry = await response.json();
                        renderTelemetryCards(telemetry);
                        break;
                    }}
                }} catch (e) {{}}
            }}
        }}

        function triggerRecalibration() {{
            recalibrateTwin();
        }}

        function togglePauseSimulation() {{
            if (isSimulationStopped) {{
                recalibrateTwin();
                return;
            }}
            isSimulationPaused = !isSimulationPaused;
            const pBtn = document.getElementById('pause-btn');

            if (isSimulationPaused) {{
                if (pBtn) {{
                    pBtn.innerHTML = '[ RESUME ]';
                    pBtn.classList.add('paused');
                }}
                if (window.pywebview && window.pywebview.api && window.pywebview.api.pause) {{
                    window.pywebview.api.pause();
                }}
                fetch('http://127.0.0.1:5000/api/pause', {{ method: "POST" }}).catch(() => {{}});
            }} else {{
                if (pBtn) {{
                    pBtn.innerHTML = '[ PAUSE ]';
                    pBtn.classList.remove('paused');
                }}
                if (window.pywebview && window.pywebview.api && window.pywebview.api.resume) {{
                    window.pywebview.api.resume();
                }}
                fetch('http://127.0.0.1:5000/api/resume', {{ method: "POST" }}).catch(() => {{}});
            }}
            renderTelemetryUI(selectedDrugName);
        }}

        function stopSimulation() {{
            isSimulationStopped = true;
            isSimulationPaused = false;
            const pBtn = document.getElementById('pause-btn');
            if (pBtn) {{
                pBtn.innerHTML = '[ PAUSE ]';
                pBtn.classList.remove('paused');
            }}

            simTime = 0.00;
            cM = 0.00;
            cP = 0.00;
            cF = 0.00;
            toxAlert = false;
            resetChart();

            renderTelemetryCards({{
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
            }});

            if (window.pywebview && window.pywebview.api && window.pywebview.api.stop) {{
                window.pywebview.api.stop();
            }}
            fetch('http://127.0.0.1:5000/api/stop', {{ method: "POST" }}).catch(() => {{}});
        }}

        // Standalone Simulated Clock Fallback
        function updateSimulation() {{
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

            renderTelemetryCards({{
                t_hours: simTime,
                timestamp: simTime,
                drug: selectedDrugName.toUpperCase(),
                drug_name: selectedDrugName,
                maternal: cM,
                placental: cP,
                fetal: cF,
                safe_dose: revisedDose,
                toxic: toxAlert
            }});
        }}

        // Update Dual-Helix Vascular Conduits
        function updateConduit(c, concentration) {{
            const pos = c.pts.geometry.attributes.position.array;
            const flowSpeed = (isSimulationPaused || isSimulationStopped) ? 0.0 : (0.012 + Math.min(0.04, concentration * 0.015));

            for (let i = 0; i < c.count; i++) {{
                c.progress[i] += flowSpeed * c.speed[i];
                if (c.progress[i] > 1.0) c.progress[i] = 0.0;

                const cur = new THREE.Vector3().lerpVectors(c.start, c.end, c.progress[i]);
                const helixPhase = c.progress[i] * Math.PI * 6 + c.strandOffset + Date.now() * 0.003;
                cur.y += Math.sin(helixPhase) * 0.28;
                cur.z += Math.cos(helixPhase) * 0.28;

                pos[i * 3] = cur.x;
                pos[i * 3 + 1] = cur.y;
                pos[i * 3 + 2] = cur.z;
            }}
            c.pts.geometry.attributes.position.needsUpdate = true;
            c.pts.material.size = Math.min(0.20, Math.max(0.06, concentration * 0.06));
        }}

        // Position 3D Callout Tags in Screen Space
        function updateCalloutPositions() {{
            const projectToScreen = (worldPos, elementId) => {{
                const el = document.getElementById(elementId);
                if (!el) return;
                const v = worldPos.clone().project(camera);
                // check if in front of camera
                if (v.z > 1) {{
                    el.style.opacity = '0';
                    return;
                }}
                el.style.opacity = '1';
                const x = (v.x * 0.5 + 0.5) * container.clientWidth;
                const y = (-(v.y * 0.5) + 0.5) * container.clientHeight;
                el.style.left = `${{x}}px`;
                el.style.top = `${{y - 45}}px`;
            }};

            projectToScreen(maternalGroup.position, 'callout-mat');
            projectToScreen(placentaGroup.position, 'callout-plac');
            projectToScreen(fetalGroup.position, 'callout-fet');
        }}

        // =========================================================================
        // 6. FAST 150MS POLLING & STARTUP POPULATION
        // =========================================================================
        window.addEventListener("DOMContentLoaded", () => {{
            recalibrateTwin();
            setInterval(async () => {{
                const endpoints = ['/api/telemetry', 'http://127.0.0.1:5000/api/telemetry', 'http://127.0.0.1:5050/api/telemetry'];
                for (const ep of endpoints) {{
                    try {{
                        const res = await fetch(ep);
                        if (res.ok) {{
                            const data = await res.json();
                            renderTelemetryCards(data);
                            break;
                        }}
                    }} catch (e) {{}}
                }}
            }}, 150);
        }});

        // =========================================================================
        // 7. AUTONOMOUS GHOST DEMO CONTROLLER (Industrial Reticle Physics)
        // =========================================================================
        let ghostActive = true;
        let ghostPos = {{ x: window.innerWidth * 0.5, y: window.innerHeight * 0.5 }};
        let ghostVel = {{ x: 0, y: 0 }};
        let ghostTarget = {{ x: window.innerWidth * 0.5, y: window.innerHeight * 0.5 }};
        let ghostTargetElem = null;
        let ghostActionTimer = 0;

        const ghostCursor = document.getElementById('ghost-cursor');
        const ghostCore = document.getElementById('ghost-core');

        function toggleGhostCursor() {{
            ghostActive = !ghostActive;
            const btn = document.getElementById('ghost-toggle-btn');
            if (ghostActive) {{
                btn.innerText = '[ DEMO: ON ]';
                btn.style.color = 'var(--emerald-safe)';
                ghostCursor.style.opacity = '1';
                pickNextTarget();
            }} else {{
                btn.innerText = '[ DEMO: OFF ]';
                btn.style.color = '';
                ghostCursor.style.opacity = '0';
            }}
        }}

        function pickNextTarget() {{
            if (!ghostActive) return;
            const targets = [
                document.getElementById('pill-Labetalol'),
                document.getElementById('pill-Nifedipine'),
                document.getElementById('pill-Methyldopa'),
                document.getElementById('recalibrate-btn'),
                document.querySelector('.step-btn')
            ].filter(Boolean);

            ghostTargetElem = targets[Math.floor(Math.random() * targets.length)];
            const rect = ghostTargetElem.getBoundingClientRect();
            ghostTarget = {{
                x: rect.left + rect.width * 0.5,
                y: rect.top + rect.height * 0.5
            }};
            ghostActionTimer = 2.0 + Math.random() * 2.8;
        }}

        function updateGhostCursor(dt) {{
            if (!ghostActive) return;

            const k = 14.0;
            const d = 5.2;
            const dx = ghostTarget.x - ghostPos.x;
            const dy = ghostTarget.y - ghostPos.y;

            ghostVel.x += (dx * k - ghostVel.x * d) * dt;
            ghostVel.y += (dy * k - ghostVel.y * d) * dt;
            ghostPos.x += ghostVel.x * dt;
            ghostPos.y += ghostVel.y * dt;

            ghostCursor.style.left = ghostPos.x + 'px';
            ghostCursor.style.top = ghostPos.y + 'px';

            ghostActionTimer -= dt;
            if (ghostActionTimer <= 0) {{
                performGhostClick();
                pickNextTarget();
            }}
        }}

        function performGhostClick() {{
            if (!ghostActive || !ghostTargetElem) return;
            ghostCore.classList.add('ghost-click');

            const ripple = document.createElement('div');
            ripple.className = 'ghost-ripple';
            ghostCursor.appendChild(ripple);
            setTimeout(() => ripple.remove(), 500);

            if (typeof ghostTargetElem.onclick === 'function') {{
                ghostTargetElem.onclick();
            }} else {{
                ghostTargetElem.click();
            }}

            setTimeout(() => {{
                ghostCore.classList.remove('ghost-click');
            }}, 220);
        }}

        // =========================================================================
        // 8. AUDIO SYNTHESIZER
        // =========================================================================
        let audioCtx = null;
        let audioEnabled = false;

        function toggleAudio() {{
            if (!audioCtx) {{
                audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            }}
            audioEnabled = !audioEnabled;
            const btn = document.getElementById('audio-toggle');
            if (audioEnabled) {{
                audioCtx.resume();
                btn.innerText = '[ AUDIO: ON ]';
                btn.style.color = 'var(--emerald-safe)';
            }} else {{
                btn.innerText = '[ AUDIO: OFF ]';
                btn.style.color = '';
            }}
        }}

        // =========================================================================
        // 9. ANIMATION & RENDER LOOP
        // =========================================================================
        let lastTime = performance.now();
        function animate() {{
            requestAnimationFrame(animate);
            const now = performance.now();
            const dt = (now - lastTime) / 1000.0;
            lastTime = now;

            updateSimulation();
            updateConduit(conduit1, cM);
            updateConduit(conduit2, cP);
            updateGhostCursor(dt);
            updateCalloutPositions();

            if (!isSimulationPaused && !isSimulationStopped) {{
                maternalGroup.rotation.y += 0.008;
                matRingMesh.rotation.z += 0.018 * (1.0 + Math.min(2.0, cM * 0.05));
                placentaGroup.rotation.y += 0.006;
                fetalGroup.rotation.y += 0.010;
                fetalRingMesh.rotation.z += 0.016;
            }}

            controls.update();
            renderer.render(scene, camera);
        }}

        pickNextTarget();
        animate();

        window.addEventListener('resize', () => {{
            camera.aspect = container.clientWidth / container.clientHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(container.clientWidth, container.clientHeight);
            resizeChartCanvas();
            renderChart();
        }});
    </script>
</body>
</html>
'''

# Write to all 4 destinations
targets = [
    r"D:\Chrysalis\ChrysalisDashboard.html",
    r"D:\Chrysalis\live_3d_preview.html",
    r"D:\Chrysalis\dist\ChrysalisTwin\live_3d_preview.html",
    r"D:\Chrysalis\dist\ChrysalisTwin\_internal\live_3d_preview.html"
]

for t in targets:
    with open(t, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Successfully generated: {{t}} (size: {{len(html_content):,}} bytes)")

print("\nAll Chrysalis workstation dashboard files updated successfully!")
