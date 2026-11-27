"""
CHRYSALIS: Local UDP Telemetry Verification Client
==================================================
Listens on 127.0.0.1:5055 and prints formatted real-time telemetry packets.
"""

import socket
import json

UDP_HOST = "127.0.0.1"
UDP_PORT = 5055

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_HOST, UDP_PORT))

print(f"[*] Chrysalis Telemetry Monitor listening on {UDP_HOST}:{UDP_PORT}...")
print("-" * 75)
print(f"{'TIME (hrs)':<12} | {'MATERNAL':<12} | {'PLACENTA':<12} | {'FETAL':<12} | {'STATUS':<10} | {'DOSE (mg)'}")
print("-" * 75)

try:
    while True:
        data, _ = sock.recvfrom(2048)
        packet = json.loads(data.decode("utf-8"))
        
        status_str = "[ALERT!]" if packet["toxicity_warning"] else "NORMAL"
        print(f"T+{packet['timestamp']:05.2f}h     | "
              f"{packet['maternal_concentration']:06.3f} mg/L | "
              f"{packet['placental_concentration']:06.3f} mg/L | "
              f"{packet['fetal_concentration']:06.3f} mg/L | "
              f"{status_str:<10} | "
              f"{packet['revised_dose_mg']:05.1f} mg")
except KeyboardInterrupt:
    print("\n[*] Monitor stopped.")
finally:
    sock.close()
