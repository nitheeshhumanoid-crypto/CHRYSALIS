"""
CHRYSALIS: Maternal-Fetal Pharmacokinetic (PK) Digital Twin
===========================================================
Native Standalone 3D Desktop Application & Edge-AI Engine
Author: Senior Edge-AI Architect & Computational Biology Programmer
"""

import sys
import os
import time
import json
import threading
import socket
from typing import Dict, Any, Optional

import torch
import webview

# Import Core Clinical Pharmacokinetic Engine & Library from backend.py
from backend import ChrysalisTwinOrchestrator, DRUG_PROFILES, DRUG_LIBRARY, calculate_patient_volumes

current_telemetry: Dict[str, Any] = {
    "patient_id": "PT-8042",
    "drug_name": "Labetalol",
    "timestamp": 0.0,
    "maternal_concentration": 0.0,
    "placental_concentration": 0.0,
    "fetal_concentration": 0.0,
    "toxicity_warning": False,
    "revised_dose_mg": 16.1,
    "toxicity_threshold": 0.25,
    "patient_weight_kg": 70.0,
    "gestation_weeks": 34.0,
    "drug": "LABETALOL",
    "t_hours": 0.0,
    "maternal": 0.0,
    "placental": 0.0,
    "fetal": 0.0,
    "safe_dose": 16.1,
    "toxic": False
}
is_running: bool = True
window_ready: bool = False
main_window = None


class DesktopJsBridge:
    """
    Two-way bridge between HTML/JavaScript front-end and Python engine.
    Provides zero-latency direct method invocation and UDP fallback.
    """
    def __init__(self, orchestrator: ChrysalisTwinOrchestrator):
        self.orchestrator = orchestrator

    def recalibrate(self, config_str: str) -> str:
        """
        Applies clinical reconfiguration directly and broadcasts on Port 5056.
        Returns immediate telemetry JSON string at T = 0.00h.
        """
        try:
            print(f"[CHRYSALIS DESKTOP] Clinical command received: {config_str}")
            config_dict = json.loads(config_str) if isinstance(config_str, str) else config_str
            
            # 1. Apply in-engine directly for zero-latency instant reset
            telemetry = self.orchestrator.apply_clinical_reconfiguration(config_dict)

            # 2. Also forward to UDP 5056 for external network listeners
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock.sendto(config_str.encode("utf-8"), ("127.0.0.1", 5056))
                sock.close()
            except Exception:
                pass

            return json.dumps(telemetry)
        except Exception as e:
            print(f"[CHRYSALIS DESKTOP ERROR] Recalibrate error: {e}")
            return json.dumps(self.orchestrator.get_current_telemetry())

    def get_telemetry(self) -> str:
        """Returns current live telemetry as JSON."""
        return json.dumps(self.orchestrator.get_current_telemetry())

    def pause(self):
        """Pauses the PyTorch ODE integration and clock."""
        self.orchestrator.pause_simulation()
        self._send_udp_command("pause")

    def resume(self):
        """Resumes the PyTorch ODE integration."""
        self.orchestrator.resume_simulation()
        self._send_udp_command("resume")

    def toggle_pause(self):
        """Toggles pause/resume state."""
        if self.orchestrator.is_paused:
            self.resume()
        else:
            self.pause()

    def stop(self):
        """Stops the simulation, wiping state tensors and resetting to T=0.00h."""
        self.orchestrator.stop_simulation()
        self._send_udp_command("stop")

    def _send_udp_command(self, cmd: str):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(json.dumps({"command": cmd}).encode("utf-8"), ("127.0.0.1", 5056))
            sock.close()
        except Exception:
            pass


def on_telemetry_packet(packet: Dict[str, Any]):
    """
    Direct callback from the 100ms / 10Hz PyTorch simulation loop.
    Pushes telemetry updates with sub-millisecond latency directly to the WebGL UI.
    """
    global current_telemetry, window_ready, main_window
    current_telemetry = packet
    if window_ready and main_window is not None:
        try:
            pkt_json = json.dumps(packet)
            main_window.evaluate_js(
                f"if (window.updateTelemetry) window.updateTelemetry({pkt_json}); "
                f"if (window.renderTelemetryCards) window.renderTelemetryCards({pkt_json});"
            )
        except Exception:
            pass


def main():
    global is_running, window_ready, main_window

    print("==========================================================================")
    print("CHRYSALIS: Maternal-Fetal Pharmacokinetic (PK) Digital Twin Engine")
    print("Edge-AI Standalone Desktop Application Launching...")
    print("==========================================================================")

    # 1. Resolve live 3D preview HTML path (Check physical disk paths first so updates apply instantly)
    base_dir = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    candidate_html_paths = [
        r"D:\Chrysalis\dist\ChrysalisTwin\live_3d_preview.html",
        r"D:\Chrysalis\dist\ChrysalisTwin\ChrysalisDashboard.html",
        r"D:\Chrysalis\live_3d_preview.html",
        r"D:\Chrysalis\ChrysalisDashboard.html",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "live_3d_preview.html"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "ChrysalisDashboard.html"),
        os.path.join(base_dir, "live_3d_preview.html"),
        os.path.join(base_dir, "ChrysalisDashboard.html"),
    ]

    active_html = ""
    for p in candidate_html_paths:
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                active_html = f.read()
            print(f"[CHRYSALIS DESKTOP] Loaded UI template from: {p}")
            break

    if not active_html:
        raise FileNotFoundError("Could not locate live_3d_preview.html or ChrysalisDashboard.html")

    # 2. Instantiate and launch the Core Orchestrator with direct telemetry callback
    orchestrator = ChrysalisTwinOrchestrator(telemetry_callback=on_telemetry_packet)
    engine_thread = threading.Thread(
        target=orchestrator.run_simulation,
        daemon=True,
        name="Chrysalis-PK-SimulationEngine"
    )
    engine_thread.start()

    # 3. Create Desktop Native Window with Two-Way JS Bridge
    api = DesktopJsBridge(orchestrator)
    main_window = webview.create_window(
        title="Chrysalis // Maternal-Fetal PK Digital Twin",
        html=active_html,
        js_api=api,
        width=1920,
        height=1080,
        min_size=(1280, 720),
        resizable=True,
        background_color="#030306"
    )

    def mark_window_ready():
        global window_ready
        time.sleep(0.1)  # Minimal startup delay to render cards immediately
        window_ready = True
        print("[CHRYSALIS DESKTOP] WebGL viewport initialized. Real-time telemetry linked.")
        # Immediately push initial T=0 state
        init_pkt = orchestrator.get_current_telemetry()
        on_telemetry_packet(init_pkt)

    threading.Thread(target=mark_window_ready, daemon=True).start()

    # 4. Start Native GUI Event Loop
    webview.start()
    is_running = False
    orchestrator.is_listening = False


if __name__ == "__main__":
    main()

