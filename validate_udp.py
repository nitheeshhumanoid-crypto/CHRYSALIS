"""
CHRYSALIS UDP Bridge Validation Test
Verifies all 4 control commands: pause, resume, stop, recalibrate
"""
import sys, json, socket, time, threading

sys.path.insert(0, r'D:\Chrysalis')

RESULTS = {}

def run_backend_briefly():
    from backend import ChrysalisTwinOrchestrator
    orch = ChrysalisTwinOrchestrator()
    t = threading.Thread(target=orch.run_simulation, daemon=True)
    t.start()
    return orch

def send_udp(payload_dict):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.sendto(json.dumps(payload_dict).encode(), ('127.0.0.1', 5056))
    s.close()

orch = run_backend_briefly()
time.sleep(0.7)  # Let listener thread bind

# TEST 1: Pause
send_udp({'command': 'pause'})
time.sleep(0.4)
RESULTS['pause'] = orch.is_paused
print(f"  pause -> is_paused={orch.is_paused}")

# TEST 2: Resume
send_udp({'command': 'resume'})
time.sleep(0.4)
RESULTS['resume'] = (not orch.is_paused and not orch.is_stopped)
print(f"  resume -> is_paused={orch.is_paused}, is_stopped={orch.is_stopped}")

# TEST 3: Stop
send_udp({'command': 'stop'})
time.sleep(0.4)
RESULTS['stop'] = orch.is_stopped
print(f"  stop -> is_stopped={orch.is_stopped}")

# TEST 4: Recalibrate to Nifedipine
send_udp({'drug': 'Nifedipine', 'weight_kg': 65.0, 'gestation_weeks': 36.0, 'dose_mg': 20.0})
time.sleep(0.7)
RESULTS['recalibrate'] = (orch.active_drug_name == 'Nifedipine')
print(f"  recalibrate -> active_drug={orch.active_drug_name}")

orch.is_listening = False

print('')
print('=== CHRYSALIS UDP BRIDGE VALIDATION RESULTS ===')
for name, passed in RESULTS.items():
    status = 'PASS' if passed else 'FAIL'
    print(f'  [{status}] {name.upper()} command verified.')

all_pass = all(RESULTS.values())
print(f'=== OVERALL: {"ALL PASS" if all_pass else "FAILURES DETECTED"} ===')
sys.exit(0 if all_pass else 1)
