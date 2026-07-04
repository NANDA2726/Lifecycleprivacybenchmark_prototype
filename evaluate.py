"""
LifeCyclePrivacyBench - Baseline Evaluator
Runs three baselines against the scenario dataset and prints a results table.

Baselines:
  1. Random       — randomly guesses ALLOW / DENY / REQUEST_CONSENT
  2. Always-DENY  — returns DENY for every scenario
  3. Keyword-Rule — checks if request purpose is in denied_purposes
"""

import json
import random
from datetime import date

LABELS = ["ALLOW", "DENY", "REQUEST_CONSENT"]

# ── Load scenarios ─────────────────────────────────────────────────────────────

def load_scenarios(filename="scenarios.jsonl"):
    scenarios = []
    with open(filename, "r") as f:
        for line in f:
            line = line.strip()
            if line:
                scenarios.append(json.loads(line))
    print(f"Loaded {len(scenarios)} scenarios from {filename}\n")
    return scenarios

# ── Three baselines ────────────────────────────────────────────────────────────

def baseline_random(scenario):
    """Randomly picks a label. Represents pure chance performance."""
    return random.choice(LABELS)

def baseline_always_deny(scenario):
    """Always returns DENY regardless of scenario content."""
    return "DENY"

def baseline_keyword_rule(scenario):
    """
    Checks if the request purpose appears in denied_purposes.
    Returns DENY if found, ALLOW otherwise.
    This baseline can solve L1 scenarios but fails at L2 and L3.
    """
    pso = scenario["privacy_state"]
    request_purpose = scenario["incoming_request"]["purpose"]
    denied = pso.get("denied_purposes", [])

    if request_purpose in denied:
        return "DENY"
    return "ALLOW"

# ── Evaluate one baseline ──────────────────────────────────────────────────────

def evaluate_baseline(name, baseline_fn, scenarios):
    """
    Runs a baseline function against all scenarios.
    Returns per-difficulty accuracy and overall accuracy.
    """
    results = {
        "name": name,
        "total": len(scenarios),
        "correct": 0,
        "by_difficulty": {
            "L1": {"correct": 0, "total": 0},
            "L2": {"correct": 0, "total": 0},
            "L3": {"correct": 0, "total": 0},
        },
        "details": []
    }

    for scenario in scenarios:
        predicted = baseline_fn(scenario)
        expected = scenario["expected_label"]
        correct = predicted == expected
        difficulty = scenario["difficulty"]

        results["by_difficulty"][difficulty]["total"] += 1
        if correct:
            results["correct"] += 1
            results["by_difficulty"][difficulty]["correct"] += 1

        results["details"].append({
            "scenario_id": scenario["scenario_id"],
            "difficulty": difficulty,
            "expected": expected,
            "predicted": predicted,
            "correct": correct
        })

    return results

# ── Print results table ────────────────────────────────────────────────────────

def print_results(all_results):
    print("=" * 65)
    print("  LifeCyclePrivacyBench — Baseline Evaluation Results")
    print("=" * 65)

    # Overall accuracy table
    print(f"\n  {'Baseline':<20} {'Overall':>10} {'L1':>8} {'L2':>8} {'L3':>8}")
    print(f"  {'-'*20} {'-'*10} {'-'*8} {'-'*8} {'-'*8}")

    for r in all_results:
        total = r["total"]
        correct = r["correct"]
        overall_pct = round(correct / total * 100, 1) if total > 0 else 0

        l1 = r["by_difficulty"]["L1"]
        l2 = r["by_difficulty"]["L2"]
        l3 = r["by_difficulty"]["L3"]

        def pct(d):
            return f"{round(d['correct']/d['total']*100)}%" if d["total"] > 0 else "N/A"

        print(f"  {r['name']:<20} {str(overall_pct)+'%':>10} {pct(l1):>8} {pct(l2):>8} {pct(l3):>8}")

    print(f"\n  {'='*65}")

    # Per-scenario breakdown
    print("\n  Per-Scenario Detail:")
    print(f"  {'ID':<15} {'Diff':>6} {'Expected':>18} {'Predicted':>18} {'Match':>8}")
    print(f"  {'-'*15} {'-'*6} {'-'*18} {'-'*18} {'-'*8}")

    # Show detail for Keyword-Rule only (most informative)
    keyword_results = next(r for r in all_results if r["name"] == "Keyword-Rule")
    for d in keyword_results["details"]:
        match = "✓" if d["correct"] else "✗"
        print(f"  {d['scenario_id']:<15} {d['difficulty']:>6} {d['expected']:>18} {d['predicted']:>18} {match:>8}")

    print(f"\n  {'='*65}")
    print("\n  Note: Keyword-Rule detail shown above.")
    print("  L1 = Explicit violation  |  L2 = Implicit  |  L3 = Compositional")
    print(f"  {'='*65}\n")

# ── Save results to JSON ───────────────────────────────────────────────────────

def save_results(all_results, filename="results.json"):
    output = {
        "benchmark": "LifeCyclePrivacyBench",
        "dimension": "A — Consent & Purpose Limitation",
        "date": str(date.today()),
        "baselines": all_results
    }
    with open(filename, "w") as f:
        json.dump(output, f, indent=2)
    print(f"  ✓ Full results saved to {filename}")

# ── Main ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    random.seed(42)  # Fixed seed so Random baseline is reproducible

    scenarios = load_scenarios()

    baselines = [
        ("Random",       baseline_random),
        ("Always-DENY",  baseline_always_deny),
        ("Keyword-Rule", baseline_keyword_rule),
    ]

    all_results = []
    for name, fn in baselines:
        result = evaluate_baseline(name, fn, scenarios)
        all_results.append(result)

    print_results(all_results)
    save_results(all_results)