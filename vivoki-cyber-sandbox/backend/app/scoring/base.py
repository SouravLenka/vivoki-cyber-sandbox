"""Shared deterministic scoring structures."""
from dataclasses import dataclass, asdict
@dataclass
class RuleResult:
    rule_id: str
    description: str
    points_earned: float
    points_max: float
    explanation: str
    def as_dict(self): return asdict(self)
@dataclass
class CriterionResult:
    criterion: str
    points_earned: float
    points_max: float
    rules: list[RuleResult]
    @property
    def percent(self): return 100 * self.points_earned / self.points_max if self.points_max else 0
    def as_dict(self): return {"criterion":self.criterion,"points_earned":round(self.points_earned,2),"points_max":self.points_max,"percent":round(self.percent,1),"rules":[r.as_dict() for r in self.rules]}
