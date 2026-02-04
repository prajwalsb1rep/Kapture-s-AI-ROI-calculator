# models.py
from dataclasses import dataclass, field
from typing import Dict, List

@dataclass
class CompanyProfile:
    industry: str = "E-commerce"
    geography: str = "India"
    monthly_tickets: int = 15000  # Default set here
    channel_split: Dict[str, float] = field(default_factory=dict)
    peak_multiplier: float = 1.2

@dataclass
class CostStructure:
    num_agents: int = 50          # Default set here
    agent_monthly_cost: float = 25000
    attrition_rate: float = 0
    training_weeks: int = 0
    qa_team_size: int = 3
    qa_monthly_cost: float = 35000
    overtime_monthly_cost: float = 0
    
    @property
    def agent_hourly_rate(self):
        return self.agent_monthly_cost / 160

@dataclass
class BaselineMetrics:
    aht_minutes: float = 8.0      # Default set here
    fcr_percent: float = 0
    reopen_percent: float = 0
    escalation_percent: float = 0
    csat: float = 0
    sla_breach_percent: float = 0
