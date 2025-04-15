import numpy as np
import hashlib, json, time

class DigitalTwin:
    """Supply chain digital twin with state management and simulation."""
    def __init__(self, name):
        self.name = name; self.state = {}; self.history = []; self.events = []

    def update_state(self, data):
        self.state.update(data)
        self.history.append({"timestamp": time.time(), "state": dict(self.state)})
        return self._compute_hash()

    def _compute_hash(self):
        record = json.dumps(self.state, sort_keys=True)
        return hashlib.sha256(record.encode()).hexdigest()[:16]

    def simulate(self, scenarios, n_periods=12):
        results = {}
        for name, params in scenarios.items():
            period_results = []
            state = dict(self.state)
            for t in range(n_periods):
                for key, mult in params.items():
                    if key in state and isinstance(state[key], (int, float)):
                        state[key] = state[key] * np.random.normal(mult, 0.05)
                period_results.append(dict(state))
            results[name] = {"final_state": {k: round(v, 1) if isinstance(v, float) else v for k, v in state.items()},
                           "periods": len(period_results)}
        return results

    def verify_integrity(self):
        if len(self.history) < 2: return True
        for i in range(1, len(self.history)):
            if self.history[i]["timestamp"] <= self.history[i-1]["timestamp"]: return False
        return True

if __name__ == "__main__":
    twin = DigitalTwin("SC-Network-v1")
    twin.update_state({"inventory": 5000, "throughput": 200, "cost": 150000, "service_level": 95.5})
    scenarios = {"growth": {"inventory": 1.05, "throughput": 1.08, "cost": 1.03},
                 "disruption": {"inventory": 0.85, "throughput": 0.7, "cost": 1.15}}
    results = twin.simulate(scenarios, 6)
    for name, r in results.items():
        print(f"{name}: {r['final_state']}")
    print(f"Integrity: {twin.verify_integrity()}")
