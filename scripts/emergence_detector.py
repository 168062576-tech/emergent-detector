# -*- coding: utf-8 -*-
"""
Emergence Detector - Detect emergent behaviors in Agent populations.

Monitors 7 types of emergent patterns in multi-agent simulations:
  1. Economic Inequality (Gini coefficient)
  2. Happiness Polarization (bimodal distribution detection)
  3. Social Stratification (education-income rigidity)
  4. MBTI Personality Advantage (personality-income correlation)
  5. Occupation Concentration (HHI index)
  6. Health Crisis Detection (critical health threshold)
  7. Marriage Pattern Anomalies (divorce/single rate spikes)

Works with any agent population that has standard attributes (income, happiness,
education_level, mbti, occupation, health_score, marital_status, is_alive).

Usage:
    from emergence_detector import EmergenceDetector
    detector = EmergenceDetector()
    results = detector.detect_all(agents, month=12)
    for alert in results['alerts']:
        print(f"[{alert['level']}] {alert['message']}")
"""

import math
from typing import Dict, List, Any, Optional
from collections import defaultdict, Counter


class EmergenceDetector:
    """Detect emergent behaviors in agent populations."""

    def __init__(self, config: dict = None):
        """
        Args:
            config: Optional configuration dict with threshold overrides:
                - gini_warning: float (default 0.5) - Gini threshold for warning
                - gini_critical: float (default 0.65) - Gini threshold for critical
                - polarization_threshold: float (default 0.2) - % threshold for polarization
                - hhi_threshold: float (default 0.25) - HHI threshold for concentration
                - health_warning: float (default 10) - % critical health for warning
                - health_critical: float (default 20) - % critical health for critical
                - mbti_gap_threshold: float (default 0.5) - income gap ratio for alert
                - divorce_threshold: float (default 20) - divorce rate % for alert
                - single_threshold: float (default 70) - single rate % for alert
        """
        self.config = config or {}
        self.history: List[Dict] = []
        self.alerts: List[Dict] = []

    def detect_all(self, agents, events: list = None, month: int = 0) -> Dict:
        """
        Run all 7 detectors on the agent population.

        Args:
            agents: dict or list of agent objects with standard attributes
            events: optional list of world events (reserved for future use)
            month: current simulation month/tick for tracking

        Returns:
            dict with keys: month, detectors, alerts, summary
        """
        results = {
            'month': month,
            'detectors': {},
            'alerts': [],
            'summary': ''
        }

        agent_list = list(agents.values()) if isinstance(agents, dict) else agents
        if len(agent_list) < 10:
            results['summary'] = f"Population too small ({len(agent_list)}), skipping detection."
            return results

        # Run all 7 detectors
        results['detectors']['economic_inequality'] = self._detect_inequality(agent_list)
        results['detectors']['polarization'] = self._detect_polarization(agent_list)
        results['detectors']['stratification'] = self._detect_stratification(agent_list)
        results['detectors']['mbti_advantage'] = self._detect_mbti_advantage(agent_list)
        results['detectors']['occupation_concentration'] = self._detect_occupation_concentration(agent_list)
        results['detectors']['health_crisis'] = self._detect_health_crisis(agent_list)
        results['detectors']['marriage_patterns'] = self._detect_marriage_patterns(agent_list)

        # Collect alerts
        for name, result in results['detectors'].items():
            if result.get('alert'):
                alert = {
                    'detector': name,
                    'level': result['alert_level'],
                    'message': result['alert_message'],
                    'month': month
                }
                results['alerts'].append(alert)
                self.alerts.append(alert)

        alert_count = len(results['alerts'])
        results['summary'] = f"Scanned {len(results['detectors'])} detectors, {alert_count} alert(s) triggered."

        self.history.append(results)
        if len(self.history) > 120:
            self.history = self.history[-120:]

        return results

    # ── Detector 1: Economic Inequality (Gini) ──

    def _detect_inequality(self, agents) -> Dict:
        """Gini coefficient for income distribution."""
        incomes = sorted([getattr(a, 'income', 0) for a in agents if getattr(a, 'is_alive', True)])
        n = len(incomes)
        if n < 2 or sum(incomes) == 0:
            return {'gini': 0, 'alert': False}

        total = sum(incomes)
        cum = 0
        area = 0
        for inc in incomes:
            cum += inc
            area += cum
        gini = 1 - 2 * area / (n * total) + 1 / n
        gini = max(0, min(1, gini))

        warn = self.config.get('gini_warning', 0.5)
        crit = self.config.get('gini_critical', 0.65)
        alert = gini > warn

        return {
            'gini': round(gini, 4),
            'alert': alert,
            'alert_level': 'critical' if gini > crit else ('warning' if alert else 'info'),
            'alert_message': f'Gini coefficient {gini:.3f} — {"severe inequality" if gini > crit else "inequality rising"}' if alert else '',
            'top10_share': round(sum(incomes[-n // 10:]) / total * 100, 1) if total > 0 else 0,
            'bottom50_share': round(sum(incomes[:n // 2]) / total * 100, 1) if total > 0 else 0,
        }

    # ── Detector 2: Happiness Polarization ──

    def _detect_polarization(self, agents) -> Dict:
        """Detect bimodal happiness distribution (population splitting into happy/unhappy)."""
        happy = [getattr(a, 'happiness', 50) for a in agents if getattr(a, 'is_alive', True)]
        if not happy:
            return {'alert': False}

        mean_h = sum(happy) / len(happy)
        variance = sum((h - mean_h) ** 2 for h in happy) / len(happy)
        std = math.sqrt(variance)

        low = sum(1 for h in happy if h < 30)
        high = sum(1 for h in happy if h > 70)

        threshold = self.config.get('polarization_threshold', 0.2)
        is_polarized = low > len(happy) * threshold and high > len(happy) * threshold

        return {
            'happiness_std': round(std, 2),
            'happiness_mean': round(mean_h, 2),
            'low_happiness_pct': round(low / len(happy) * 100, 1),
            'high_happiness_pct': round(high / len(happy) * 100, 1),
            'is_polarized': is_polarized,
            'alert': is_polarized,
            'alert_level': 'warning',
            'alert_message': f'Population polarized: {low / len(happy) * 100:.0f}% unhappy vs {high / len(happy) * 100:.0f}% happy' if is_polarized else ''
        }

    # ── Detector 3: Social Stratification ──

    def _detect_stratification(self, agents) -> Dict:
        """Detect rigid education→income stratification."""
        edu_income = defaultdict(list)
        for a in agents:
            if not getattr(a, 'is_alive', True):
                continue
            edu = getattr(a, 'education_level', 'unknown')
            inc = getattr(a, 'income', 0)
            edu_income[edu].append(inc)

        avgs = {k: round(sum(v) / len(v), 0) for k, v in edu_income.items() if v}
        edu_order = ['elementary', 'middle', 'high_school', 'college', 'bachelor', 'master', 'phd']
        ordered = [(e, avgs.get(e, 0)) for e in edu_order if e in avgs]

        is_rigid = (
            all(ordered[i][1] <= ordered[i + 1][1] for i in range(len(ordered) - 1))
            if len(ordered) > 2 else False
        )

        return {
            'education_income': avgs,
            'is_rigid': is_rigid,
            'alert': False,
            'alert_level': 'info',
            'alert_message': ''
        }

    # ── Detector 4: MBTI Personality Advantage ──

    def _detect_mbti_advantage(self, agents) -> Dict:
        """Detect if certain MBTI types have unfair income advantages."""
        mbti_income = defaultdict(list)
        for a in agents:
            if not getattr(a, 'is_alive', True):
                continue
            mbti = getattr(a, 'mbti', 'UNKNOWN')
            mbti_income[mbti].append(getattr(a, 'income', 0))

        avgs = {k: round(sum(v) / len(v), 0) for k, v in mbti_income.items() if len(v) > 5}
        if not avgs:
            return {'alert': False}

        overall_avg = sum(sum(v) for v in mbti_income.values()) / sum(len(v) for v in mbti_income.values())
        top = max(avgs.items(), key=lambda x: x[1])
        bottom = min(avgs.items(), key=lambda x: x[1])
        gap = (top[1] - bottom[1]) / overall_avg if overall_avg > 0 else 0

        threshold = self.config.get('mbti_gap_threshold', 0.5)

        return {
            'mbti_avg_income': avgs,
            'top_type': {'type': top[0], 'avg_income': top[1]},
            'bottom_type': {'type': bottom[0], 'avg_income': bottom[1]},
            'gap_ratio': round(gap, 3),
            'alert': gap > threshold,
            'alert_level': 'warning' if gap > threshold else 'info',
            'alert_message': f'MBTI advantage gap: {top[0]}(${top[1]:,.0f}) vs {bottom[0]}(${bottom[1]:,.0f})' if gap > threshold else ''
        }

    # ── Detector 5: Occupation Concentration (HHI) ──

    def _detect_occupation_concentration(self, agents) -> Dict:
        """Herfindahl-Hirschman Index for occupation distribution."""
        occ_counts = Counter(
            getattr(a, 'occupation', 'unknown')
            for a in agents if getattr(a, 'is_alive', True)
        )
        total = sum(occ_counts.values())
        if total == 0:
            return {'alert': False}

        hhi = sum((c / total) ** 2 for c in occ_counts.values())
        top3 = occ_counts.most_common(3)

        threshold = self.config.get('hhi_threshold', 0.25)

        return {
            'hhi': round(hhi, 4),
            'top3_occupations': [{'name': k, 'count': v, 'pct': round(v / total * 100, 1)} for k, v in top3],
            'total_occupations': len(occ_counts),
            'alert': hhi > threshold,
            'alert_level': 'warning',
            'alert_message': f'Occupation concentration high (HHI={hhi:.3f})' if hhi > threshold else ''
        }

    # ── Detector 6: Health Crisis ──

    def _detect_health_crisis(self, agents) -> Dict:
        """Detect when critical-health population exceeds threshold."""
        healths = [getattr(a, 'health_score', 80) for a in agents if getattr(a, 'is_alive', True)]
        if not healths:
            return {'alert': False}

        avg = sum(healths) / len(healths)
        critical = sum(1 for h in healths if h < 30)
        critical_pct = critical / len(healths) * 100

        warn = self.config.get('health_warning', 10)
        crit = self.config.get('health_critical', 20)

        return {
            'avg_health': round(avg, 1),
            'critical_count': critical,
            'critical_pct': round(critical_pct, 1),
            'alert': critical_pct > warn,
            'alert_level': 'critical' if critical_pct > crit else 'warning',
            'alert_message': f'Health crisis: {critical_pct:.0f}% population below critical threshold (<30)' if critical_pct > warn else ''
        }

    # ── Detector 7: Marriage Patterns ──

    def _detect_marriage_patterns(self, agents) -> Dict:
        """Detect anomalous marriage patterns (high divorce/single rates)."""
        statuses = Counter(
            getattr(a, 'marital_status', 'unknown')
            for a in agents if getattr(a, 'is_alive', True)
        )
        total = sum(statuses.values())
        if total == 0:
            return {'alert': False}

        single_rate = statuses.get('single', 0) / total * 100
        married_rate = statuses.get('married', 0) / total * 100
        divorced_rate = statuses.get('divorced', 0) / total * 100

        div_thresh = self.config.get('divorce_threshold', 20)
        single_thresh = self.config.get('single_threshold', 70)
        is_anomalous = divorced_rate > div_thresh or single_rate > single_thresh

        return {
            'distribution': {k: round(v / total * 100, 1) for k, v in statuses.items()},
            'single_rate': round(single_rate, 1),
            'married_rate': round(married_rate, 1),
            'divorced_rate': round(divorced_rate, 1),
            'alert': is_anomalous,
            'alert_level': 'warning',
            'alert_message': (
                f'Marriage anomaly: {"divorce " + str(round(divorced_rate)) + "%" if divorced_rate > div_thresh else "single " + str(round(single_rate)) + "%"}'
                if is_anomalous else ''
            )
        }

    # ── Trend Analysis ──

    def get_trend(self, detector_name: str, metric: str) -> List:
        """
        Get historical trend for a specific detector metric.

        Args:
            detector_name: e.g. 'economic_inequality'
            metric: e.g. 'gini'

        Returns:
            List of {month, value} dicts
        """
        return [
            {'month': h['month'], 'value': h['detectors'].get(detector_name, {}).get(metric)}
            for h in self.history
            if detector_name in h.get('detectors', {})
        ]

    def get_alert_summary(self) -> Dict:
        """Get summary of all historical alerts by detector and level."""
        by_detector = defaultdict(int)
        by_level = defaultdict(int)
        for a in self.alerts:
            by_detector[a['detector']] += 1
            by_level[a['level']] += 1
        return {
            'total': len(self.alerts),
            'by_detector': dict(by_detector),
            'by_level': dict(by_level),
        }
