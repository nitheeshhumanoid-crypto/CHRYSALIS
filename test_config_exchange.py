import socket
import json
import time

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Test Labetalol: 72kg, 34 weeks, 150mg
payload = {
    "drug": "Labetalol",
    "weight_kg": 72.0,
    "gestation_weeks": 34.0,
    "dose_mg": 150.0
}
sock.sendto(json.dumps(payload).encode("utf-8"), ("127.0.0.1", 5056))
print("[TEST] Transmitted Labetalol configuration to Port 5056.")
time.sleep(0.1)

receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
receiver.bind(("127.0.0.1", 5055))
receiver.settimeout(2.0)

for _ in range(3):
    data, _ = receiver.recvfrom(4096)
    pkt = json.loads(data.decode("utf-8"))
    print(f"[TEST TELEMETRY]: Drug={pkt.get('drug_name')} | T={pkt.get('timestamp')}h | C_m={pkt.get('maternal_concentration')} | C_f={pkt.get('fetal_concentration')} | Alert={pkt.get('toxicity_warning')} | Thresh={pkt.get('toxicity_threshold')}")

sock.close()
receiver.close()
