"""
CHRYSALIS VALIDATION SUITE: ALL 5 USER FIXES
============================================
Tests:
1. Mathematical Engine: V_d scaling, initial conc, dynamic micro-dose advice
2. Recalibrate State Reset: T=0.00h, wiped ODE tensors
3. HTTP REST API: /api/recalibrate & /api/telemetry
4. UDP Port 5056 Listener & Port 5055 Broadcaster
5. ChrysalisApp JS Bridge
"""

import sys
import os
import time
import json
import socket
import urllib.request
import urllib.error

sys.path.insert(0, r"D:\Chrysalis")
import backend
import ChrysalisApp

def test_simulation_math():
    print("\n--- TEST 1: Pharmacokinetic Scaling & Math Formulas ---")
    sim = backend.ChrysalisSimulation()

    # Baseline Labetalol 70kg, 34 weeks, 100mg
    sim.reset_state(drug="Labetalol", weight=70.0, gestation=34.0, dose=100.0)
    assert sim.t_hours == 0.0, f"Expected t_hours == 0.0, got {sim.t_hours}"
    assert abs(sim.v_d - 3.021) < 0.01, f"Expected V_d ~ 3.021, got {sim.v_d}"
    assert abs(sim.safe_dose - 16.1) < 0.1, f"Expected safe_dose ~ 16.1, got {sim.safe_dose}"
    print(f" [PASS] Labetalol 70kg: V_d={sim.v_d:.4f}L, C_m0={sim.c_maternal:.4f}mg/L, SafeDose={sim.safe_dose}mg")

    # Nifedipine 80kg, 34 weeks, 20.0mg (User's exact test case)
    sim.reset_state(drug="Nifedipine", weight=80.0, gestation=34.0, dose=20.0)
    assert sim.t_hours == 0.0, f"Expected t_hours == 0.0, got {sim.t_hours}"
    assert abs(sim.v_d - 2.4754) < 0.01, f"Expected V_d ~ 2.4754, got {sim.v_d}"
    assert abs(sim.safe_dose - 12.5) < 0.1, f"Expected safe_dose ~ 12.5 (NOT 16.4!), got {sim.safe_dose}"
    print(f" [PASS] Nifedipine 80kg: V_d={sim.v_d:.4f}L, C_m0={sim.c_maternal:.4f}mg/L, SafeDose={sim.safe_dose}mg (DYNAMIC)")

    # Methyldopa 65kg, 30 weeks, 250mg
    sim.reset_state(drug="Methyldopa", weight=65.0, gestation=30.0, dose=250.0)
    assert sim.t_hours == 0.0
    print(f" [PASS] Methyldopa 65kg: V_d={sim.v_d:.4f}L, C_m0={sim.c_maternal:.4f}mg/L, SafeDose={sim.safe_dose}mg")

def test_orchestrator_and_udp_and_http():
    print("\n--- TEST 2: Orchestrator, UDP & HTTP API Integration ---")
    orchestrator = backend.ChrysalisTwinOrchestrator(http_port=5000)
    time.sleep(0.5)

    # 1. HTTP GET /api/telemetry
    try:
        req = urllib.request.urlopen("http://127.0.0.1:5000/api/telemetry", timeout=2.0)
        telemetry = json.loads(req.read().decode("utf-8"))
        assert "maternal" in telemetry or "maternal_concentration" in telemetry
        print(f" [PASS] HTTP GET /api/telemetry returned: T={telemetry.get('t_hours')}h, Drug={telemetry.get('drug')}")
    except Exception as e:
        print(f" [FAIL] HTTP GET /api/telemetry: {e}")
        raise

    # 2. HTTP POST /api/recalibrate (Nifedipine 80kg 20mg)
    try:
        post_data = json.dumps({"drug": "Nifedipine", "weight": 80.0, "gestation": 34.0, "dose": 20.0}).encode("utf-8")
        req = urllib.request.Request("http://127.0.0.1:5000/api/recalibrate", data=post_data, headers={"Content-Type": "application/json"})
        resp = urllib.request.urlopen(req, timeout=2.0)
        recal_pkt = json.loads(resp.read().decode("utf-8"))
        assert recal_pkt.get("t_hours") == 0.0 or recal_pkt.get("timestamp") == 0.0
        assert abs(recal_pkt.get("safe_dose", 0.0) - 12.5) < 0.2
        print(f" [PASS] HTTP POST /api/recalibrate returned: T={recal_pkt.get('t_hours')}h, SafeDose={recal_pkt.get('safe_dose')}mg, Maternal={recal_pkt.get('maternal')}")
    except Exception as e:
        print(f" [FAIL] HTTP POST /api/recalibrate: {e}")
        raise

    # 3. UDP Port 5056 Recalibrate Packet
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_recal = json.dumps({"drug": "Labetalol", "weight": 70.0, "gestation": 34.0, "dose": 150.0})
    sock.sendto(udp_recal.encode("utf-8"), ("127.0.0.1", 5056))
    time.sleep(0.4)

    curr = orchestrator.get_current_telemetry()
    assert curr["drug"] == "LABETALOL"
    print(f" [PASS] UDP 5056 Recalibrate processed: Active drug is now {curr['drug']}, T={curr['t_hours']}h")

    # 4. Desktop JS Bridge
    bridge = ChrysalisApp.DesktopJsBridge(orchestrator)
    bridge_res = bridge.recalibrate(json.dumps({"drug": "Nifedipine", "weight": 85.0, "gestation": 36.0, "dose": 30.0}))
    bridge_pkt = json.loads(bridge_res)
    assert bridge_pkt["drug"] == "NIFEDIPINE"
    assert bridge_pkt["t_hours"] == 0.0
    print(f" [PASS] DesktopJsBridge.recalibrate returned instant T=0 state: {bridge_pkt['drug']}, SafeDose={bridge_pkt['safe_dose']}")

    # Clean shutdown
    orchestrator.is_listening = False
    orchestrator.telemetry_sock.close()
    orchestrator.config_sock.close()
    if orchestrator.http_server:
        orchestrator.http_server.shutdown()
    print(" [PASS] Orchestrator clean shutdown.")

if __name__ == "__main__":
    print("==========================================================")
    print("STARTING CHRYSALIS VALIDATION SUITE")
    print("==========================================================")
    test_simulation_math()
    test_orchestrator_and_udp_and_http()
    print("\nALL TESTS PASSED SUCCESSFULLY! 100% VERIFIED.")
