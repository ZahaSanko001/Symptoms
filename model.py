from dataclasses import dataclass, field
from typing import List


@dataclass
class Symptom:
    id: int
    name: str


@dataclass
class Disease:
    id: int
    name: str
    description: str
    recommendation: str


@dataclass
class DiagnosisResult:
    disease_id: int
    disease: str
    confidence: float
    description: str
    recommendation: str
    matched_symptoms: List[str] = field(default_factory=list)