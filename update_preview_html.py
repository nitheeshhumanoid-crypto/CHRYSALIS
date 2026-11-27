import os

# Read transparent base64 logo
base64_path = r"D:\Chrysalis\logo_transparent_base64.txt"
if not os.path.exists(base64_path):
    base64_path = r"D:\Chrysalis\logo_base64.txt"

if os.path.exists(base64_path):
    with open(base64_path, "r", encoding="utf-8") as f:
        logo_b64 = f.read().strip()
else:
    logo_b64 = ""

html_code = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Chrysalis // Ultra-Immersive 3D Maternal-Fetal Digital Twin</title>
    <style>
        body, html {{
            margin: 0;
            padding: 0;
            width: 100%;
            height: 100%;
            overflow: hidden;
            background-color: #030306;
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
            color: #ffffff;
            user-select: none;
        }}
        #canvas-container {{
            width: 100%;
            height: 100%;
            position: absolute;
            top: 0;
            left: 0;
            z-index: 1;
        }}

        /* =========================================================================
           1. LOGO AT TOP-LEFT (Pure Transparency, Floating Glowing Emblem)
           ========================================================================= */
        #logo-container {{
            position: absolute;
            top: 8px;
            left: 14px;
            width: 82px;
            height: 82px;
            z-index: 30;
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            display: flex;
            align-items: center;
            justify-content: center;
            pointer-events: auto;
            animation: logo-breathe 5.0s infinite ease-in-out;
        }}
        #chrysalis-logo-img {{
            width: 80px;
            height: 80px;
            object-fit: contain;
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            animation: logo-glow 8.0s infinite alternate ease-in-out;
        }}
        @keyframes logo-breathe {{
            0%, 100% {{ transform: scale(1.00); }}
            50% {{ transform: scale(1.04); }}
        }}
        @keyframes logo-glow {{
            0% {{
                filter: drop-shadow(0 0 10px rgba(163, 36, 234, 0.85)) drop-shadow(0 0 20px rgba(123, 31, 162, 0.4));
            }}
            100% {{
                filter: drop-shadow(0 0 14px rgba(255, 213, 79, 0.9)) drop-shadow(0 0 24px rgba(255, 179, 0, 0.45));
            }}
        }}

        /* =========================================================================
           2. SLEEK TOP-BAR CLINICAL CONTROLS (Horizontal across top)
           ========================================================================= */
        #clinical-topbar {{
            position: absolute;
            top: 10px;
            left: 104px;
            right: 14px;
            height: 78px;
            background: rgba(10, 10, 22, 0.88);
            border: 1px solid rgba(179, 136, 255, 0.35);
            border-radius: 14px;
            padding: 0 16px;
            backdrop-filter: blur(20px);
            box-shadow: 0 12px 36px rgba(0, 0, 0, 0.75), 0 0 20px rgba(123, 31, 162, 0.2);
            z-index: 25;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            box-sizing: border-box;
        }}
        .topbar-group {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        .topbar-brand {{
            display: flex;
            flex-direction: column;
            gap: 4px;
        }}
        .brand-title {{
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 2px;
            color: #ffd54f;
            display: flex;
            align-items: center;
            gap: 6px;
            text-transform: uppercase;
        }}
        .brand-title span.purple {{ color: #ce93d8; font-weight: 600; }}
        .panel-dot {{
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #00e676;
            box-shadow: 0 0 10px #00e676;
            display: inline-block;
        }}
        .drug-pills {{
            display: flex;
            gap: 4px;
        }}
        .drug-pill {{
            padding: 5px 12px;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1px;
            border-radius: 6px;
            border: 1px solid rgba(255, 255, 255, 0.18);
            background: rgba(255, 255, 255, 0.06);
            color: #cfd8dc;
            cursor: pointer;
            transition: all 0.2s ease;
        }}
        .drug-pill:hover {{
            background: rgba(179, 136, 255, 0.25);
            color: #fff;
        }}
        .drug-pill.active {{
            background: #ffd54f;
            color: #120024;
            border-color: #ffd54f;
            box-shadow: 0 0 14px rgba(255, 213, 79, 0.6);
        }}

        .param-control {{
            display: flex;
            flex-direction: column;
            gap: 3px;
        }}
        .param-label {{
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1.5px;
            color: #b0bec5;
            text-transform: uppercase;
        }}
        .param-input-wrap {{
            display: flex;
            align-items: center;
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.18);
            border-radius: 8px;
            overflow: hidden;
        }}
        .step-btn {{
            background: rgba(255, 255, 255, 0.08);
            border: none;
            color: #ffd54f;
            font-size: 14px;
            font-weight: 700;
            width: 24px;
            height: 28px;
            cursor: pointer;
            transition: background 0.15s;
        }}
        .step-btn:hover {{
            background: rgba(255, 213, 79, 0.3);
        }}
        .param-input {{
            width: 48px;
            background: transparent;
            border: none;
            color: #fff;
            font-size: 13px;
            font-weight: 700;
            text-align: center;
            outline: none;
            font-family: inherit;
        }}
        .param-unit {{
            font-size: 10px;
            font-weight: 700;
            color: #ce93d8;
            padding-right: 6px;
        }}

        .recalibrate-btn {{
            padding: 9px 16px;
            background: linear-gradient(135deg, #7b1fa2, #e040fb);
            border: 1px solid rgba(255, 255, 255, 0.3);
            border-radius: 8px;
            color: #fff;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1.2px;
            cursor: pointer;
            transition: all 0.25s ease;
            box-shadow: 0 4px 16px rgba(123, 31, 162, 0.4);
            white-space: nowrap;
        }}
        .recalibrate-btn:hover {{
            background: linear-gradient(135deg, #8e24aa, #ea80fc);
            box-shadow: 0 0 20px rgba(224, 64, 251, 0.7);
            transform: translateY(-1px);
        }}

        /* Playback Control Buttons (Pause / Stop) */
        .playback-btn {{
            padding: 8px 12px;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1px;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.2s ease;
            white-space: nowrap;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            outline: none;
        }}
        .pause-btn {{
            background: rgba(255, 179, 0, 0.16);
            border: 1px solid rgba(255, 179, 0, 0.55);
            color: #ffd54f;
            box-shadow: 0 2px 8px rgba(255, 179, 0, 0.2);
        }}
        .pause-btn:hover {{
            background: rgba(255, 179, 0, 0.35);
            box-shadow: 0 0 14px rgba(255, 179, 0, 0.6);
            color: #fff;
        }}
        .pause-btn.paused {{
            background: #ffb300;
            border-color: #ffd54f;
            color: #120024;
            box-shadow: 0 0 16px rgba(255, 179, 0, 0.85);
        }}
        .stop-btn {{
            background: rgba(255, 23, 68, 0.16);
            border: 1px solid rgba(255, 23, 68, 0.55);
            color: #ff5252;
            box-shadow: 0 2px 8px rgba(255, 23, 68, 0.2);
        }}
        .stop-btn:hover {{
            background: rgba(255, 23, 68, 0.35);
            box-shadow: 0 0 14px rgba(255, 23, 68, 0.6);
            color: #fff;
        }}

        .ghost-toggle-btn {{
            padding: 8px 12px;
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 8px;
            color: #90a4ae;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1px;
            cursor: pointer;
            transition: all 0.2s ease;
            white-space: nowrap;
        }}
        .ghost-toggle-btn.active {{
            background: rgba(0, 230, 118, 0.18);
            border-color: #00e676;
            color: #00e676;
            box-shadow: 0 0 12px rgba(0, 230, 118, 0.35);
        }}

        /* Central HUD Overlay */
        #hud-overlay {{
            position: absolute;
            top: 100px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 10;
            text-align: center;
            pointer-events: none;
        }}
        .hud-badge-title {{
            font-size: 10px;
            font-weight: 800;
            letter-spacing: 3px;
            color: #ffd54f;
            text-transform: uppercase;
            text-shadow: 0 0 12px rgba(255, 213, 79, 0.6);
            margin-bottom: 4px;
        }}
        .hud-status {{
            font-size: 13px;
            font-weight: 700;
            letter-spacing: 2px;
            padding: 5px 16px;
            background: rgba(18, 14, 38, 0.85);
            border: 1px solid rgba(179, 136, 255, 0.4);
            border-radius: 20px;
            display: inline-block;
            backdrop-filter: blur(12px);
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.6);
            color: #e1bee7;
        }}
        .hud-status.alert-active {{
            border-color: #ff1744;
            background: rgba(60, 0, 10, 0.88);
            color: #ff5252;
            box-shadow: 0 0 24px rgba(255, 23, 68, 0.7);
            animation: alert-pulse 0.7s infinite alternate ease-in-out;
        }}
        @keyframes alert-pulse {{
            0% {{ transform: scale(1.0); }}
            100% {{ transform: scale(1.04); }}
        }}

        /* Bottom Readout Cards */
        #metrics-bar {{
            position: absolute;
            bottom: 18px;
            left: 50%;
            transform: translateX(-50%);
            display: flex;
            gap: 16px;
            z-index: 10;
            pointer-events: none;
        }}
        .metric-card {{
            background: rgba(12, 10, 24, 0.88);
            border-radius: 12px;
            padding: 12px 20px;
            min-width: 170px;
            text-align: center;
            backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.12);
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.7);
        }}
        .card-maternal {{
            border-top: 3px solid #ab47bc;
            box-shadow: 0 0 20px rgba(171, 71, 188, 0.25);
        }}
        .card-placenta {{
            border-top: 3px solid #ffd54f;
            box-shadow: 0 0 20px rgba(255, 213, 79, 0.25);
        }}
        .card-fetal {{
            border-top: 3px solid #5c6bc0;
            box-shadow: 0 0 20px rgba(92, 107, 192, 0.25);
            transition: all 0.3s ease;
        }}
        .card-fetal.toxic-card {{
            border-top: 3px solid #ff1744 !important;
            box-shadow: 0 0 28px rgba(255, 23, 68, 0.7) !important;
            animation: card-alert-shake 0.4s infinite alternate ease-in-out;
        }}
        @keyframes card-alert-shake {{
            0% {{ transform: translateY(0); }}
            100% {{ transform: translateY(-3px); }}
        }}
        .card-autograd {{
            border-top: 3px solid #00e676;
            box-shadow: 0 0 20px rgba(0, 230, 118, 0.25);
        }}
        .metric-label {{
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1.5px;
            color: #90a4ae;
            text-transform: uppercase;
            margin-bottom: 4px;
        }}
        .metric-val {{
            font-size: 18px;
            font-weight: 800;
            font-family: 'Consolas', monospace;
            letter-spacing: 0.5px;
        }}
        .val-purple {{ color: #ce93d8; }}
        .val-gold {{ color: #ffe082; }}
        .val-fetal {{ color: #9fa8da; }}
        .val-fetal.toxic {{ color: #ff5252; }}
        .val-green {{ color: #69f0ae; }}

        /* Audio Synthesizer Button */
        #audio-toggle {{
            position: absolute;
            bottom: 18px;
            right: 18px;
            z-index: 20;
            background: rgba(18, 14, 38, 0.85);
            border: 1px solid rgba(179, 136, 255, 0.4);
            border-radius: 8px;
            padding: 8px 14px;
            color: #b0bec5;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1px;
            cursor: pointer;
            backdrop-filter: blur(10px);
            transition: all 0.2s ease;
        }}
        #audio-toggle:hover {{
            background: rgba(179, 136, 255, 0.3);
            color: #fff;
        }}

        /* Simulated Human Ghost Cursor (Ultra Smooth Physics Spring) */
        #ghost-cursor {{
            position: absolute;
            width: 22px;
            height: 22px;
            pointer-events: none;
            z-index: 9999;
            transform: translate(-50%, -50%);
            transition: opacity 0.3s;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        .ghost-core {{
            width: 10px;
            height: 10px;
            background: #00e676;
            border-radius: 50%;
            box-shadow: 0 0 12px #00e676, 0 0 24px rgba(0, 230, 118, 0.8);
            border: 1.5px solid #ffffff;
            transition: transform 0.15s ease;
        }}
        .ghost-ring {{
            position: absolute;
            width: 24px;
            height: 24px;
            border: 1px dashed rgba(0, 230, 118, 0.7);
            border-radius: 50%;
            animation: ghost-spin 4s linear infinite;
        }}
        @keyframes ghost-spin {{
            0% {{ transform: rotate(0deg); }}
            100% {{ transform: rotate(360deg); }}
        }}
        .ghost-click {{
            transform: scale(0.65) !important;
            background: #ffd54f !important;
            box-shadow: 0 0 16px #ffd54f, 0 0 28px rgba(255, 213, 79, 0.9) !important;
        }}
        .ghost-ripple {{
            position: absolute;
            border: 2px solid #00e676;
            border-radius: 50%;
            width: 8px;
            height: 8px;
            pointer-events: none;
            animation: ripple-effect 0.6s cubic-bezier(0.1, 0.8, 0.3, 1) forwards;
        }}
        @keyframes ripple-effect {{
            0% {{ width: 8px; height: 8px; opacity: 1; }}
            100% {{ width: 50px; height: 50px; opacity: 0; transform: translate(-21px, -21px); }}
        }}
    </style>
    <!-- Three.js + OrbitControls -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
</head>
<body>

    <!-- 1. Pure Seamless Transparent Logo Emblem (Top-Left) -->
    <div id="logo-container">
        <img id="chrysalis-logo-img" src="data:image/png;base64,{logo_b64}" alt="Chrysalis Emblem" />
    </div>

    <!-- 2. Sleek Top Bar Clinical Controls -->
    <div id="clinical-topbar">
        <!-- Brand & Drug Selection -->
        <div class="topbar-group">
            <div class="topbar-brand">
                <div class="brand-title"><span class="panel-dot"></span> CHRYSALIS <span class="purple">// PK TWIN</span></div>
                <div class="drug-pills">
                    <button class="drug-pill active" id="pill-Labetalol" onclick="selectDrug('Labetalol')">Labetalol</button>
                    <button class="drug-pill" id="pill-Nifedipine" onclick="selectDrug('Nifedipine')">Nifedipine</button>
                    <button class="drug-pill" id="pill-Methyldopa" onclick="selectDrug('Methyldopa')">Methyldopa</button>
                </div>
            </div>
        </div>

        <!-- Clinical Patient Metrics Inputs -->
        <div class="topbar-group">
            <div class="param-control">
                <span class="param-label">Weight</span>
                <div class="param-input-wrap">
                    <button class="step-btn" onclick="adjustParam('patient-weight', -5)">-</button>
                    <input type="number" id="patient-weight" class="param-input" value="70.0" min="40" max="150" step="0.5">
                    <button class="step-btn" onclick="adjustParam('patient-weight', 5)">+</button>
                    <span class="param-unit">kg</span>
                </div>
            </div>

            <div class="param-control">
                <span class="param-label">Gestation</span>
                <div class="param-input-wrap">
                    <button class="step-btn" onclick="adjustParam('gestation-weeks', -1)">-</button>
                    <input type="number" id="gestation-weeks" class="param-input" value="34.0" min="20" max="42" step="1">
                    <button class="step-btn" onclick="adjustParam('gestation-weeks', 1)">+</button>
                    <span class="param-unit">wks</span>
                </div>
            </div>

            <div class="param-control">
                <span class="param-label">Dose</span>
                <div class="param-input-wrap">
                    <button class="step-btn" onclick="adjustDoseStep(-1)">-</button>
                    <input type="number" id="drug-dose" class="param-input" value="150.0" min="1" max="1000" step="5">
                    <button class="step-btn" onclick="adjustDoseStep(1)">+</button>
                    <span class="param-unit">mg</span>
                </div>
            </div>
        </div>

        <!-- Recalibrate & Playback Controls -->
        <div class="topbar-group">
            <button id="recalibrate-btn" class="recalibrate-btn" onclick="triggerRecalibration()">
                ⚡ RECALIBRATE CLINICAL TWIN
            </button>
            <button id="pause-btn" class="playback-btn pause-btn" onclick="togglePauseSimulation()">
                ⏸ PAUSE
            </button>
            <button id="stop-btn" class="playback-btn stop-btn" onclick="stopSimulation()">
                ⏹ STOP
            </button>
            <button id="ghost-toggle-btn" class="ghost-toggle-btn active" onclick="toggleGhostCursor()">
                🎮 DEMO: ON
            </button>
        </div>
    </div>

    <!-- Central Telemetry Status Badge -->
    <div id="hud-overlay">
        <div class="hud-badge-title">MATERNAL-PLACENTAL-FETAL PHARMACOKINETIC ENGINE</div>
        <div id="hud-status-badge" class="hud-status">STATUS: HOMEOSTASIS | T + 0.00 hrs | DRUG: LABETALOL</div>
    </div>

    <!-- Three.js 3D Viewport Canvas -->
    <div id="canvas-container"></div>

    <!-- Audio Synthesizer Toggle -->
    <button id="audio-toggle" onclick="toggleAudio()">🔊 AUDIO SYNTH: OFF</button>

    <!-- Bottom Readout Cards -->
    <div id="metrics-bar">
        <div class="metric-card card-maternal" id="card-mat">
            <div class="metric-label">Maternal Stream</div>
            <div id="m-val" class="metric-val val-purple">0.0000 mg/L</div>
        </div>
        <div class="metric-card card-placenta" id="card-plac">
            <div class="metric-label">Placental Barrier</div>
            <div id="p-val" class="metric-val val-gold">0.0000 mg/L</div>
        </div>
        <div class="metric-card card-fetal" id="card-fet">
            <div class="metric-label">Fetal Circulation</div>
            <div id="f-val" class="metric-val val-fetal">0.0000 mg/L</div>
        </div>
        <div class="metric-card card-autograd" id="card-auto">
            <div class="metric-label">Edge-AI Titration</div>
            <div id="dose-val" class="metric-val val-green">150.0 mg</div>
        </div>
    </div>

    <!-- Ghost Cursor for Organic Self-Running Demo Mode -->
    <div id="ghost-cursor">
        <div class="ghost-ring"></div>
        <div class="ghost-core" id="ghost-core"></div>
    </div>

    <script>
        // =========================================================================
        // 1. THREE.JS IMMERSIVE SCENE SETUP
        // =========================================================================
        const container = document.getElementById('canvas-container');
        const scene = new THREE.Scene();
        scene.fog = new THREE.FogExp2(0x030306, 0.025);

        const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1000);
        camera.position.set(0, 1.8, 11.5);

        const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.35;
        container.appendChild(renderer.domElement);

        const controls = new THREE.OrbitControls(camera, renderer.domElement);
        controls.enableDamping = true;
        controls.dampingFactor = 0.05;
        controls.maxDistance = 22;
        controls.minDistance = 4;
        controls.autoRotate = true;
        controls.autoRotateSpeed = 0.45;

        // Ambient & Accent Lights
        const ambLight = new THREE.AmbientLight(0x18102a, 1.2);
        scene.add(ambLight);

        const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
        dirLight.position.set(5, 12, 8);
        scene.add(dirLight);

        // Core 3D Biological Nodes (Maternal, Placenta, Fetus)
        const nodeMat = (colorHex, emissiveHex, r = 1.0) => {{
            return new THREE.MeshStandardMaterial({{
                color: colorHex,
                emissive: emissiveHex,
                emissiveIntensity: 0.8,
                roughness: 0.25,
                metalness: 0.2,
                wireframe: false
            }});
        }};

        // Node 1: Maternal Compartment (Royal Purple)
        const matGeom = new THREE.IcosahedronGeometry(1.35, 3);
        const matCoreMat = nodeMat(0x6a1b9a, 0x9c27b0);
        const maternalNode = new THREE.Mesh(matGeom, matCoreMat);
        maternalNode.position.set(-4.5, 0.2, 0);
        scene.add(maternalNode);

        // Maternal Corona Aura
        const coronaGeom = new THREE.IcosahedronGeometry(1.65, 2);
        const matCoronaMat = new THREE.MeshBasicMaterial({{
            color: 0xba68c8,
            wireframe: true,
            transparent: true,
            opacity: 0.25
        }});
        const maternalCorona = new THREE.Mesh(coronaGeom, matCoronaMat);
        maternalNode.add(maternalCorona);

        // Node 2: Placental Barrier (Radiant Gold)
        const placGeom = new THREE.TorusGeometry(1.15, 0.42, 24, 48);
        const placCoreMat = nodeMat(0xff8f00, 0xffc107);
        const placentaNode = new THREE.Mesh(placGeom, placCoreMat);
        placentaNode.position.set(0, 0.2, 0);
        placentaNode.rotation.x = Math.PI / 2.3;
        scene.add(placentaNode);

        const placCoronaMat = new THREE.MeshBasicMaterial({{
            color: 0xffd54f,
            wireframe: true,
            transparent: true,
            opacity: 0.3
        }});
        const placentaCorona = new THREE.Mesh(new THREE.TorusGeometry(1.45, 0.2, 16, 32), placCoronaMat);
        placentaNode.add(placentaCorona);

        // Node 3: Fetal Compartment (Protected Blue-Violet / Crimson Alert)
        const fetalGeom = new THREE.SphereGeometry(0.88, 32, 32);
        const fetalCoreMat = nodeMat(0x283593, 0x3949ab);
        const fetalNode = new THREE.Mesh(fetalGeom, fetalCoreMat);
        fetalNode.position.set(4.5, 0.2, 0);
        scene.add(fetalNode);

        const fetalCoronaMat = new THREE.MeshBasicMaterial({{
            color: 0x7986cb,
            wireframe: true,
            transparent: true,
            opacity: 0.3
        }});
        const fetalCorona = new THREE.Mesh(new THREE.SphereGeometry(1.15, 16, 16), fetalCoronaMat);
        fetalNode.add(fetalCorona);

        // Toxicity Shockwave Ring (Active when threshold exceeded)
        const ringGeom = new THREE.RingGeometry(1.2, 1.45, 64);
        const ringMat = new THREE.MeshBasicMaterial({{
            color: 0xff1744,
            side: THREE.DoubleSide,
            transparent: true,
            opacity: 0.0
        }});
        const shockwaveMesh = new THREE.Mesh(ringGeom, ringMat);
        shockwaveMesh.position.set(4.5, 0.2, 0);
        shockwaveMesh.rotation.x = Math.PI / 2;
        scene.add(shockwaveMesh);

        // Particle Stream Conduit: Maternal -> Placenta -> Fetus
        const createConduit = (start, end, count, colorHex) => {{
            const pGeom = new THREE.BufferGeometry();
            const positions = new Float32Array(count * 3);
            const progress = new Float32Array(count);
            const speed = new Float32Array(count);

            for (let i = 0; i < count; i++) {{
                const t = Math.random();
                progress[i] = t;
                speed[i] = 0.25 + Math.random() * 0.45;
                const pos = new THREE.Vector3().lerpVectors(start, end, t);
                pos.y += (Math.random() - 0.5) * 0.6;
                pos.z += (Math.random() - 0.5) * 0.6;
                positions[i * 3] = pos.x;
                positions[i * 3 + 1] = pos.y;
                positions[i * 3 + 2] = pos.z;
            }}

            pGeom.setAttribute('position', new THREE.BufferAttribute(positions, 3));
            const pMat = new THREE.PointsMaterial({{
                color: colorHex,
                size: 0.09,
                transparent: true,
                opacity: 0.75,
                blending: THREE.AdditiveBlending
            }});

            const pts = new THREE.Points(pGeom, pMat);
            scene.add(pts);
            return {{ pts, start, end, progress, speed, count }};
        }};

        const conduit1 = createConduit(maternalNode.position, placentaNode.position, 280, 0xba68c8);
        const conduit2 = createConduit(placentaNode.position, fetalNode.position, 280, 0xffd54f);

        // Floating Ambient Biological Dust / Double Helix
        const helixGeom = new THREE.BufferGeometry();
        const helixCount = 450;
        const helixPos = new Float32Array(helixCount * 3);
        for (let i = 0; i < helixCount; i++) {{
            const u = (i / helixCount) * 22.0 - 11.0;
            const strand = (i % 2 === 0) ? 1 : -1;
            helixPos[i * 3] = u;
            helixPos[i * 3 + 1] = Math.sin(u * 0.8) * 1.6 * strand - 2.2;
            helixPos[i * 3 + 2] = Math.cos(u * 0.8) * 1.6 * strand;
        }}
        helixGeom.setAttribute('position', new THREE.BufferAttribute(helixPos, 3));
        const helixMat = new THREE.PointsMaterial({{
            color: 0xce93d8,
            size: 0.05,
            transparent: true,
            opacity: 0.45
        }});
        const helixPoints = new THREE.Points(helixGeom, helixMat);
        scene.add(helixPoints);

        // =========================================================================
        // 2. CLINICAL DRUG LIBRARY (NCBI & ClinPK Calibrated)
        // =========================================================================
        const DRUG_DEFAULTS = {{
            "Labetalol": {{ dose: 150.0, step: 25.0, tox: 0.380, safe: 150.0 }},
            "Nifedipine": {{ dose: 20.0, step: 5.0, tox: 0.035, safe: 20.0 }},
            "Methyldopa": {{ dose: 250.0, step: 50.0, tox: 1.800, safe: 250.0 }}
        }};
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

            const defaults = DRUG_DEFAULTS[name];
            if (defaults) {{
                document.getElementById('drug-dose').value = defaults.dose.toFixed(1);
            }}
            triggerRecalibration();
        }}

        function adjustParam(id, delta) {{
            const el = document.getElementById(id);
            if (!el) return;
            let val = (parseFloat(el.value) || 0) + delta;
            if (id === 'patient-weight') val = Math.max(40, Math.min(150, val));
            if (id === 'gestation-weeks') val = Math.max(20, Math.min(42, val));
            el.value = val.toFixed(1);
        }}

        function adjustDoseStep(dir) {{
            const el = document.getElementById('drug-dose');
            if (!el) return;
            const step = DRUG_DEFAULTS[selectedDrugName] ? DRUG_DEFAULTS[selectedDrugName].step : 25.0;
            let val = (parseFloat(el.value) || 0) + dir * step;
            el.value = Math.max(1, val).toFixed(1);
        }}

        // =========================================================================
        // 3. REAL-TIME TELEMETRY & PLAYBACK CONTROLLER
        // =========================================================================
        let simTime = 0.0;
        let cM = 1.8;
        let cP = 0.45;
        let cF = 0.12;
        let revisedDose = 150.0;
        let toxAlert = false;
        let isLiveTelemetry = false;
        let isSimulationPaused = false;
        let isSimulationStopped = false;

        window.updateTelemetry = function(pkt) {{
            isLiveTelemetry = true;
            if (!pkt) return;
            simTime = pkt.timestamp !== undefined ? pkt.timestamp : simTime;
            cM = pkt.maternal_concentration !== undefined ? pkt.maternal_concentration : cM;
            cP = pkt.placental_concentration !== undefined ? pkt.placental_concentration : cP;
            cF = pkt.fetal_concentration !== undefined ? pkt.fetal_concentration : cF;
            toxAlert = pkt.toxicity_warning || false;
            revisedDose = pkt.revised_dose_mg || revisedDose;

            if (pkt.is_paused !== undefined) {{
                isSimulationPaused = pkt.is_paused;
                const pBtn = document.getElementById('pause-btn');
                if (pBtn) {{
                    if (isSimulationPaused) {{
                        pBtn.innerHTML = '▶ RESUME';
                        pBtn.classList.add('paused');
                    }} else {{
                        pBtn.innerHTML = '⏸ PAUSE';
                        pBtn.classList.remove('paused');
                    }}
                }}
            }}
            if (pkt.is_stopped !== undefined) {{
                isSimulationStopped = pkt.is_stopped;
            }}

            renderTelemetryUI(pkt.drug_name || selectedDrugName);
        }};

        function renderTelemetryUI(drugName) {{
            document.getElementById('m-val').innerText = cM.toFixed(4) + ' mg/L';
            document.getElementById('p-val').innerText = cP.toFixed(4) + ' mg/L';
            const fValElem = document.getElementById('f-val');
            fValElem.innerText = cF.toFixed(4) + ' mg/L';
            document.getElementById('dose-val').innerText = revisedDose.toFixed(1) + ' mg';

            const badge = document.getElementById('hud-status-badge');
            const fetCard = document.getElementById('card-fet');

            if (isSimulationStopped) {{
                badge.className = 'hud-status';
                badge.innerHTML = `<span style="color:#ff5252">⏹ SIMULATION STOPPED</span> | T + 0.00 hrs | DRUG: ${{drugName.toUpperCase()}}`;
                fValElem.className = 'metric-val val-fetal';
                if (fetCard) fetCard.classList.remove('toxic-card');
            }} else if (isSimulationPaused) {{
                badge.className = 'hud-status';
                badge.innerHTML = `<span style="color:#ffd54f">⏸ SIMULATION PAUSED</span> | T + ${{simTime.toFixed(2)}} hrs | DRUG: ${{drugName.toUpperCase()}}`;
                fValElem.className = 'metric-val val-fetal';
                if (fetCard) fetCard.classList.remove('toxic-card');
            }} else if (toxAlert) {{
                badge.className = 'hud-status alert-active';
                badge.innerText = `[!CRITICAL ALERT!] ${{drugName.toUpperCase()}} TOXICITY DETECTED | T + ${{simTime.toFixed(2)}}h | TITRATING SAFE DOSE: ${{revisedDose.toFixed(1)}} mg`;
                fValElem.className = 'metric-val val-fetal toxic';
                if (fetCard) fetCard.classList.add('toxic-card');
            }} else {{
                badge.className = 'hud-status';
                badge.innerText = `STATUS: HOMEOSTASIS | T + ${{simTime.toFixed(2)}} hrs | DRUG: ${{drugName.toUpperCase()}}`;
                fValElem.className = 'metric-val val-fetal';
                if (fetCard) fetCard.classList.remove('toxic-card');
            }}

            matCoreMat.emissiveIntensity = Math.min(5.0, Math.max(0.5, cM * 2.2));
            placCoreMat.emissiveIntensity = Math.min(5.0, Math.max(0.5, cP * 2.5));

            if (toxAlert && !isSimulationStopped) {{
                const pulse = 1.8 + Math.sin(Date.now() * 0.015) * 1.5;
                fetalCoreMat.color.setHex(0xd50000);
                fetalCoreMat.emissive.setHex(0xff1744);
                fetalCoreMat.emissiveIntensity = pulse * 2.6;
                fetalCoronaMat.color.setHex(0xff1744);

                const ringProgress = (Date.now() % 1000) / 1000;
                shockwaveMesh.scale.set(1 + ringProgress * 1.8, 1 + ringProgress * 1.8, 1);
                ringMat.opacity = (1.0 - ringProgress) * 0.9;
            }} else {{
                fetalCoreMat.color.setHex(0x3949ab);
                fetalCoreMat.emissive.setHex(0x5c6bc0);
                fetalCoreMat.emissiveIntensity = Math.min(4.0, Math.max(0.5, cF * 3.2));
                fetalCoronaMat.color.setHex(0x9fa8da);
                ringMat.opacity = 0.0;
            }}
        }}

        function triggerRecalibration() {{
            const weight = parseFloat(document.getElementById('patient-weight').value) || 70.0;
            const ga = parseFloat(document.getElementById('gestation-weeks').value) || 34.0;
            const dose = parseFloat(document.getElementById('drug-dose').value) || 150.0;

            const config = {{
                drug: selectedDrugName,
                weight_kg: weight,
                gestation_weeks: ga,
                dose_mg: dose
            }};

            // 1. Immediately reset timeline to T = 0.00h & clear playback states
            simTime = 0.00;
            isSimulationPaused = false;
            isSimulationStopped = false;

            const pBtn = document.getElementById('pause-btn');
            if (pBtn) {{
                pBtn.innerHTML = '⏸ PAUSE';
                pBtn.classList.remove('paused');
            }}

            const vM = 5.20 * (weight / 70.0);
            cM = dose / vM;
            cP = 0.00;
            cF = 0.00;
            toxAlert = false;
            revisedDose = dose;

            renderTelemetryUI(selectedDrugName);

            // 2. Transmit via PyWebView bridge to Port 5056
            const jsonStr = JSON.stringify(config);
            if (window.pywebview && window.pywebview.api && window.pywebview.api.recalibrate) {{
                window.pywebview.api.recalibrate(jsonStr);
            }}

            // 3. Visual Recalibrate Confirmation
            const btn = document.getElementById('recalibrate-btn');
            btn.style.boxShadow = '0 0 30px #00e676';
            btn.innerText = '⚡ RECALIBRATING...';
            setTimeout(() => {{
                btn.style.boxShadow = '';
                btn.innerText = '⚡ RECALIBRATE CLINICAL TWIN';
            }}, 650);
        }}

        function togglePauseSimulation() {{
            if (isSimulationStopped) {{
                triggerRecalibration();
                return;
            }}
            isSimulationPaused = !isSimulationPaused;
            const pBtn = document.getElementById('pause-btn');

            if (isSimulationPaused) {{
                if (pBtn) {{
                    pBtn.innerHTML = '▶ RESUME';
                    pBtn.classList.add('paused');
                }}
                const cmdJson = JSON.stringify({{ command: "pause" }});
                if (window.pywebview && window.pywebview.api && window.pywebview.api.recalibrate) {{
                    window.pywebview.api.recalibrate(cmdJson);
                }}
            }} else {{
                if (pBtn) {{
                    pBtn.innerHTML = '⏸ PAUSE';
                    pBtn.classList.remove('paused');
                }}
                const cmdJson = JSON.stringify({{ command: "resume" }});
                if (window.pywebview && window.pywebview.api && window.pywebview.api.recalibrate) {{
                    window.pywebview.api.recalibrate(cmdJson);
                }}
            }}
            renderTelemetryUI(selectedDrugName);
        }}

        function stopSimulation() {{
            isSimulationStopped = true;
            isSimulationPaused = false;
            const pBtn = document.getElementById('pause-btn');
            if (pBtn) {{
                pBtn.innerHTML = '⏸ PAUSE';
                pBtn.classList.remove('paused');
            }}

            simTime = 0.00;
            cM = 0.00;
            cP = 0.00;
            cF = 0.00;
            toxAlert = false;
            renderTelemetryUI(selectedDrugName);

            const cmdJson = JSON.stringify({{ command: "stop" }});
            if (window.pywebview && window.pywebview.api && window.pywebview.api.recalibrate) {{
                window.pywebview.api.recalibrate(cmdJson);
            }}
        }}

        // Standalone Simulated Clock Fallback
        function updateSimulation() {{
            if (isLiveTelemetry || isSimulationPaused || isSimulationStopped) return;
            simTime += 0.015;
            if (simTime > 24.0) simTime = 0.0;

            const rate_e = 0.15;
            const rate_p = 0.08;
            cM = Math.max(0.01, cM * Math.exp(-rate_e * 0.015));
            cP = Math.max(0.01, cP + (cM * 0.22 - cP * 0.18) * 0.015);
            cF = Math.max(0.005, cF + (cP * 0.12 - cF * 0.08) * 0.015);

            if (simTime > 6.0 && simTime < 7.0) {{
                cM += 0.8;
            }}

            const toxThreshold = DRUG_DEFAULTS[selectedDrugName] ? DRUG_DEFAULTS[selectedDrugName].tox : 0.380;
            if (cF > toxThreshold) {{
                toxAlert = true;
                revisedDose = DRUG_DEFAULTS[selectedDrugName].dose * 0.65;
            }} else {{
                toxAlert = false;
            }}

            renderTelemetryUI(selectedDrugName);
        }}

        // Update Particle Conduits
        function updateConduit(c, concentration) {{
            const pos = c.pts.geometry.attributes.position.array;
            const flowSpeed = (isSimulationPaused || isSimulationStopped) ? 0.0 : (0.008 + Math.min(0.03, concentration * 0.015));

            for (let i = 0; i < c.count; i++) {{
                c.progress[i] += flowSpeed * c.speed[i];
                if (c.progress[i] > 1.0) c.progress[i] = 0.0;

                const cur = new THREE.Vector3().lerpVectors(c.start, c.end, c.progress[i]);
                const wave = Math.sin(c.progress[i] * Math.PI * 4 + Date.now() * 0.003) * 0.22;
                cur.y += wave;

                pos[i * 3] = cur.x;
                pos[i * 3 + 1] = cur.y;
                pos[i * 3 + 2] = cur.z;
            }}
            c.pts.geometry.attributes.position.needsUpdate = true;
            c.pts.material.size = Math.min(0.20, Math.max(0.05, concentration * 0.08));
        }}

        // =========================================================================
        // 4. AUTONOMOUS GHOST DEMO CONTROLLER (Smooth Physics Spring)
        // =========================================================================
        let ghostActive = true;
        let ghostPos = {{ x: window.innerWidth * 0.5, y: window.innerHeight * 0.5 }};
        let ghostVel = {{ x: 0, y: 0 }};
        let ghostTarget = {{ x: window.innerWidth * 0.5, y: window.innerHeight * 0.5 }};
        let ghostTargetElem = null;
        let ghostActionTimer = 0;
        let ghostClickState = false;

        const ghostCursor = document.getElementById('ghost-cursor');
        const ghostCore = document.getElementById('ghost-core');

        function toggleGhostCursor() {{
            ghostActive = !ghostActive;
            const btn = document.getElementById('ghost-toggle-btn');
            if (ghostActive) {{
                btn.className = 'ghost-toggle-btn active';
                btn.innerText = '🎮 DEMO: ON';
                ghostCursor.style.opacity = '1';
                pickNextTarget();
            }} else {{
                btn.className = 'ghost-toggle-btn';
                btn.innerText = '🎮 DEMO: OFF';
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
                document.querySelector('#clinical-topbar .step-btn')
            ].filter(Boolean);

            ghostTargetElem = targets[Math.floor(Math.random() * targets.length)];
            const rect = ghostTargetElem.getBoundingClientRect();
            ghostTarget = {{
                x: rect.left + rect.width * 0.5,
                y: rect.top + rect.height * 0.5
            }};
            ghostActionTimer = 1.8 + Math.random() * 2.5;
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
            setTimeout(() => ripple.remove(), 600);

            // Execute simulated natural click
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
        // 5. AUDIO SYNTHESIZER (Auditory Telemetry Feedback)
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
                btn.innerText = '🔊 AUDIO SYNTH: ON';
                btn.style.color = '#00e676';
            }} else {{
                btn.innerText = '🔊 AUDIO SYNTH: OFF';
                btn.style.color = '#b0bec5';
            }}
        }}

        // =========================================================================
        // 6. ANIMATION & RENDER LOOP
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

            if (!isSimulationPaused && !isSimulationStopped) {{
                maternalCorona.rotation.y += 0.012;
                placentaCorona.rotation.z += 0.015;
                fetalCorona.rotation.x += 0.014;
                helixPoints.rotation.y += 0.003;
            }}

            // Cinematic Camera Sway
            const time = Date.now() * 0.0006;
            camera.position.x = Math.sin(time) * 0.35;
            camera.position.y = 0.4 + Math.cos(time * 1.2) * 0.15;

            controls.update();
            renderer.render(scene, camera);
        }}

        pickNextTarget();
        animate();

        window.addEventListener('resize', () => {{
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        }});
    </script>
</body>
</html>
"""

# Write to both locations
destinations = [
    r"D:\Chrysalis\live_3d_preview.html",
    r"D:\Chrysalis\dist\ChrysalisTwin\live_3d_preview.html"
]

for dest in destinations:
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(html_code)
    print(f"Updated: {dest} ({len(html_code)} bytes)")
