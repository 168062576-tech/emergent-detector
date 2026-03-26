---
name: emergent-detector
description: >
  Detect emergent behaviors in multi-agent simulations. Monitors 7 types of
  emergent patterns: economic inequality (Gini), happiness polarization,
  social stratification, MBTI personality advantages, occupation concentration
  (HHI), health crises, and marriage pattern anomalies. Works with any agent
  population that exposes standard attributes (income, happiness, education,
  MBTI, occupation, health, marital status). Use when building agent-based
  simulations, social simulations, population dynamics models, game NPC
  ecosystems, or any multi-agent system where you want to detect macro-level
  patterns emerging from micro-level agent interactions. Triggers: "emergent
  behavior", "detect emergence", "agent population analysis", "Gini
  coefficient", "social simulation metrics", "population monitoring",
  "multi-agent analytics".
---

# Emergent Behavior Detector

Detect macro-level emergent patterns in multi-agent populations — economic inequality,
social polarization, health crises, and more.

## Quick Start

```python
from scripts.emergence_detector import EmergenceDetector

detector = EmergenceDetector()
results = detector.detect_all(agents, month=current_month)

# Check alerts
for alert in results['alerts']:
    print(f"[{alert['level']}] {alert['detector']}: {alert['message']}")

# Track trends over time
gini_trend = detector.get_trend('economic_inequality', 'gini')
```

## What It Detects

7 detectors run in parallel on each scan:

| # | Detector | Key Metric | Alert Threshold |
|---|----------|-----------|-----------------|
| 1 | Economic Inequality | Gini coefficient | > 0.5 warn, > 0.65 critical |
| 2 | Happiness Polarization | Bimodal distribution | > 20% at extremes |
| 3 | Social Stratification | Education→income rigidity | Info only |
| 4 | MBTI Advantage | Income gap between types | Gap ratio > 0.5 |
| 5 | Occupation Concentration | HHI index | > 0.25 |
| 6 | Health Crisis | % below critical threshold | > 10% warn, > 20% critical |
| 7 | Marriage Patterns | Divorce/single rates | Divorce > 20% or single > 70% |

## Agent Interface

Agent objects need standard attributes. All are optional with graceful defaults:

```python
class Agent:
    is_alive: bool       # Filter dead agents
    income: float        # For inequality, MBTI, stratification
    happiness: float     # For polarization (0-100)
    education_level: str # elementary|middle|high_school|college|bachelor|master|phd
    mbti: str            # 4-letter MBTI code
    occupation: str      # Any string
    health_score: float  # 0-100
    marital_status: str  # single|married|divorced|widowed
```

Pass agents as `dict` (keyed by id) or `list`.

## Custom Thresholds

```python
detector = EmergenceDetector(config={
    'gini_warning': 0.45,
    'gini_critical': 0.6,
    'health_warning': 15,
})
```

See [references/detectors.md](references/detectors.md) for all config options.

## Demo

Run the bundled demo to see it in action:

```bash
cd scripts/
python demo.py --population 1000 --months 24
```

## Trend Analysis

Track any metric over time:

```python
# Get Gini coefficient history
trend = detector.get_trend('economic_inequality', 'gini')
# → [{'month': 1, 'value': 0.32}, {'month': 2, 'value': 0.34}, ...]

# Get alert summary
summary = detector.get_alert_summary()
# → {'total': 15, 'by_level': {'warning': 12, 'critical': 3}, 'by_detector': {...}}
```

## Integration Tips

- Call `detect_all()` at each simulation tick/month for continuous monitoring.
- Use `get_trend()` to build time-series visualizations.
- Combine with your simulation's event system to correlate emergent patterns with world events.
- History is auto-capped at 120 entries to prevent memory leaks.
