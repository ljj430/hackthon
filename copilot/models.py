from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List


@dataclass
class PatientCase:
    patient_id: str
    age: int
    preferred_language: str
    insurance_plan: str
    symptoms: List[str]
    requested_specialties: List[str]
    availability: List[str]
    location: str
    accessibility_needs: List[str] = field(default_factory=list)
    urgency: str = "routine"
    existing_referrals: List[str] = field(default_factory=list)


@dataclass
class IntakeSummary:
    risk_flags: List[str]
    required_services: List[str]
    constraints: Dict[str, str]
    consent_obtained: bool
    human_review_required: bool


@dataclass
class Appointment:
    service: str
    specialist: str
    day: str
    time_window: str
    estimated_wait_days: int
    location: str


@dataclass
class SchedulePlan:
    appointments: List[Appointment]
    optimization_notes: List[str]
    fairness_notes: List[str]


@dataclass
class DocumentationPacket:
    forms_required: List[str]
    insurance_actions: List[str]
    referral_tracking: List[str]
    missing_items: List[str]


@dataclass
class EducationPacket:
    instructions: List[str]
    disclaimers: List[str]
    escalation_advice: List[str]
    citations: List[str]


@dataclass
class CoordinationResult:
    intake: IntakeSummary
    schedule: SchedulePlan
    documentation: DocumentationPacket
    education: EducationPacket
    generated_on: date
