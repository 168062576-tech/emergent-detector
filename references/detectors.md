# Detector Reference

## 7 Built-in Detectors

### 1. Economic Inequality (`economic_inequality`)
- **Metric:** Gini coefficient (0–1)
- **Alert:** Gini > 0.5 (warning), > 0.65 (critical)
- **Also reports:** top 10% income share, bottom 50% income share
- **Agent attributes:** `income`, `is_alive`

### 2. Happiness Polarization (`polarization`)
- **Metric:** Bimodal distribution detection
- **Alert:** When >20% population has happiness <30 AND >20% has >70
- **Also reports:** mean, std, low/high percentages
- **Agent attributes:** `happiness`, `is_alive`

### 3. Social Stratification (`stratification`)
- **Metric:** Education→income rigidity (strict ordering)
- **Alert:** Info-only (no automatic alert)
- **Education order:** elementary → middle → high_school → college → bachelor → master → phd
- **Agent attributes:** `education_level`, `income`, `is_alive`

### 4. MBTI Personality Advantage (`mbti_advantage`)
- **Metric:** Income gap ratio between best/worst MBTI types
- **Alert:** Gap ratio > 0.5
- **Agent attributes:** `mbti`, `income`, `is_alive`

### 5. Occupation Concentration (`occupation_concentration`)
- **Metric:** Herfindahl-Hirschman Index (HHI)
- **Alert:** HHI > 0.25
- **Also reports:** top 3 occupations, total unique occupations
- **Agent attributes:** `occupation`, `is_alive`

### 6. Health Crisis (`health_crisis`)
- **Metric:** % of population with health_score < 30
- **Alert:** >10% (warning), >20% (critical)
- **Agent attributes:** `health_score`, `is_alive`

### 7. Marriage Patterns (`marriage_patterns`)
- **Metric:** Divorce rate, single rate
- **Alert:** Divorce >20% or single >70%
- **Agent attributes:** `marital_status`, `is_alive`

## Configuration Overrides

Pass a config dict to `EmergenceDetector(config={...})`:

| Key | Default | Description |
|-----|---------|-------------|
| `gini_warning` | 0.5 | Gini warning threshold |
| `gini_critical` | 0.65 | Gini critical threshold |
| `polarization_threshold` | 0.2 | Fraction for polarization |
| `hhi_threshold` | 0.25 | HHI concentration threshold |
| `health_warning` | 10 | % critical health for warning |
| `health_critical` | 20 | % critical health for critical |
| `mbti_gap_threshold` | 0.5 | MBTI income gap ratio |
| `divorce_threshold` | 20 | Divorce rate % for alert |
| `single_threshold` | 70 | Single rate % for alert |

## Agent Interface

Your agent objects need these attributes (all optional with sensible defaults):

```python
class YourAgent:
    is_alive: bool = True
    income: float = 0.0
    happiness: float = 50.0
    education_level: str = 'unknown'  # elementary|middle|high_school|college|bachelor|master|phd
    mbti: str = 'UNKNOWN'             # Any 4-letter MBTI code
    occupation: str = 'unknown'
    health_score: float = 80.0
    marital_status: str = 'unknown'   # single|married|divorced|widowed
```

Agents can be passed as a `dict` (keyed by id) or a `list`. Missing attributes default gracefully.
