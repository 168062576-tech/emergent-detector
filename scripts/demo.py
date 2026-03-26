# -*- coding: utf-8 -*-
"""
Quick demo: Generate a synthetic agent population and run emergence detection.

Usage:
    python demo.py [--population 500] [--months 24]
"""

import argparse
import random
import json
from dataclasses import dataclass, field
from emergence_detector import EmergenceDetector


MBTI_TYPES = [
    'INTJ', 'INTP', 'ENTJ', 'ENTP',
    'INFJ', 'INFP', 'ENFJ', 'ENFP',
    'ISTJ', 'ISFJ', 'ESTJ', 'ESFJ',
    'ISTP', 'ISFP', 'ESTP', 'ESFP',
]

OCCUPATIONS = [
    'engineer', 'teacher', 'doctor', 'farmer', 'merchant',
    'artist', 'soldier', 'scientist', 'politician', 'craftsman',
    'unemployed', 'student', 'retired',
]

EDUCATION_LEVELS = ['elementary', 'middle', 'high_school', 'college', 'bachelor', 'master', 'phd']

MARITAL_STATUSES = ['single', 'married', 'divorced', 'widowed']


@dataclass
class DemoAgent:
    """Minimal agent for demonstration."""
    id: int = 0
    is_alive: bool = True
    income: float = 0.0
    happiness: float = 50.0
    education_level: str = 'high_school'
    mbti: str = 'INTJ'
    occupation: str = 'unemployed'
    health_score: float = 80.0
    marital_status: str = 'single'


def generate_population(n: int) -> list:
    """Generate n agents with realistic distributions."""
    agents = []
    for i in range(n):
        edu = random.choices(
            EDUCATION_LEVELS,
            weights=[5, 10, 25, 20, 25, 10, 5],
            k=1
        )[0]

        # Income correlates with education
        edu_idx = EDUCATION_LEVELS.index(edu)
        base_income = 2000 + edu_idx * 3000
        income = max(0, random.gauss(base_income, base_income * 0.4))

        # MBTI income bonus (ENTJ/ESTJ slightly higher)
        mbti = random.choice(MBTI_TYPES)
        if mbti in ('ENTJ', 'ESTJ'):
            income *= random.uniform(1.1, 1.4)

        agents.append(DemoAgent(
            id=i,
            is_alive=random.random() > 0.02,
            income=round(income, 2),
            happiness=random.gauss(55, 20),
            education_level=edu,
            mbti=mbti,
            occupation=random.choice(OCCUPATIONS),
            health_score=max(0, min(100, random.gauss(72, 15))),
            marital_status=random.choices(
                MARITAL_STATUSES,
                weights=[30, 45, 15, 10],
                k=1
            )[0],
        ))
    return agents


def main():
    parser = argparse.ArgumentParser(description='Emergence Detector Demo')
    parser.add_argument('--population', type=int, default=500, help='Number of agents')
    parser.add_argument('--months', type=int, default=12, help='Simulation months')
    args = parser.parse_args()

    print(f"🔬 Generating {args.population} agents...")
    agents = generate_population(args.population)

    detector = EmergenceDetector()

    print(f"📊 Running detection over {args.months} months...\n")
    for month in range(1, args.months + 1):
        # Simulate mild drift each month
        for a in agents:
            if a.is_alive:
                a.income *= random.uniform(0.95, 1.08)
                a.happiness = max(0, min(100, a.happiness + random.gauss(0, 3)))
                a.health_score = max(0, min(100, a.health_score + random.gauss(-0.5, 2)))

        results = detector.detect_all(agents, month=month)

        if results['alerts']:
            print(f"Month {month:>3}: {results['summary']}")
            for alert in results['alerts']:
                icon = '🔴' if alert['level'] == 'critical' else '🟡'
                print(f"  {icon} [{alert['level']:>8}] {alert['message']}")
        else:
            print(f"Month {month:>3}: ✅ No alerts")

    # Final summary
    summary = detector.get_alert_summary()
    print(f"\n{'='*60}")
    print(f"📋 Final Summary: {summary['total']} total alerts")
    print(f"   By level: {json.dumps(summary['by_level'])}")
    print(f"   By detector: {json.dumps(summary['by_detector'])}")

    # Show Gini trend
    gini_trend = detector.get_trend('economic_inequality', 'gini')
    if gini_trend:
        ginis = [t['value'] for t in gini_trend if t['value'] is not None]
        if ginis:
            print(f"\n📈 Gini trend: {ginis[0]:.3f} → {ginis[-1]:.3f}")


if __name__ == '__main__':
    main()
