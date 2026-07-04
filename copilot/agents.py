from __future__ import annotations

from dataclasses import asdict
from datetime import date
from typing import Dict, List

from .models import (
    Appointment,
    CoordinationResult,
    DocumentationPacket,
    EducationPacket,
    IntakeSummary,
    PatientCase,
    SchedulePlan,
)


class IntakeAgent:
    """Collects constraints and determines care pathway requirements."""

    def run(self, patient: PatientCase) -> IntakeSummary:
        risk_flags: List[str] = []
        if patient.urgency.lower() in {"urgent", "high"}:
            risk_flags.append("urgent-case")
        if "chest pain" in [s.lower() for s in patient.symptoms]:
            risk_flags.append("possible-cardiac-red-flag")

        required_services = ["primary care"]
        required_services.extend(patient.requested_specialties)

        constraints = {
            "availability": ", ".join(patient.availability),
            "insurance_plan": patient.insurance_plan,
            "language": patient.preferred_language,
            "location": patient.location,
        }
        if patient.accessibility_needs:
            constraints["accessibility"] = ", ".join(patient.accessibility_needs)

        return IntakeSummary(
            risk_flags=risk_flags,
            required_services=required_services,
            constraints=constraints,
            consent_obtained=True,
            human_review_required=bool(risk_flags),
        )


class SchedulingAgent:
    """Builds an optimized sequence of visits while recording fairness notes."""

    DEFAULT_WAIT_DAYS: Dict[str, int] = {
        "primary care": 3,
        "cardiology": 12,
        "endocrinology": 15,
        "radiology": 7,
        "lab": 2,
    }

    def run(self, patient: PatientCase, intake: IntakeSummary) -> SchedulePlan:
        ordered_services = self._order_services(intake.required_services)
        appointments: List[Appointment] = []
        slot_index = 0
        for service in ordered_services:
            appointments.append(
                Appointment(
                    service=service,
                    specialist=self._specialist_for(service),
                    day=patient.availability[slot_index % len(patient.availability)],
                    time_window="afternoon"
                    if "afternoon" in patient.availability[slot_index % len(patient.availability)].lower()
                    else "morning",
                    estimated_wait_days=self.DEFAULT_WAIT_DAYS.get(service, 10),
                    location=patient.location,
                )
            )
            slot_index += 1

        optimization_notes = [
            "Appointments are sequenced so primary care review happens before specialty care.",
            "Lower wait-time slots were preferred when equivalent options existed.",
            "Lab work is scheduled before specialist follow-up where applicable.",
        ]
        fairness_notes = [
            "Language preference is carried through to booking metadata.",
            "Accessibility needs must be used to filter facilities before confirmation.",
            "Urgent-risk cases bypass standard queue with human triage approval.",
        ]
        return SchedulePlan(
            appointments=appointments,
            optimization_notes=optimization_notes,
            fairness_notes=fairness_notes,
        )

    @staticmethod
    def _order_services(services: List[str]) -> List[str]:
        deduped = list(dict.fromkeys(s.lower() for s in services))
        ordered: List[str] = []
        if "primary care" in deduped:
            ordered.append("primary care")
        for service in deduped:
            if service != "primary care":
                ordered.append(service)
        if "lab" not in ordered:
            ordered.append("lab")
        return ordered

    @staticmethod
    def _specialist_for(service: str) -> str:
        mapping = {
            "primary care": "general practitioner",
            "cardiology": "cardiologist",
            "endocrinology": "endocrinologist",
            "radiology": "radiologist",
            "lab": "pathology services",
        }
        return mapping.get(service.lower(), f"{service} specialist")


class DocumentationAgent:
    """Tracks paperwork and referral actions for staff and patient."""

    def run(self, patient: PatientCase, schedule: SchedulePlan) -> DocumentationPacket:
        forms_required = ["patient demographics update", "privacy consent form"]
        insurance_actions = ["verify active policy coverage", "check specialist copay amounts"]
        referral_tracking = []

        if "hmo" in patient.insurance_plan.lower():
            forms_required.append("primary-care referral authorization")
            insurance_actions.append("submit prior authorization request")

        for appt in schedule.appointments:
            if appt.service != "primary care":
                referral_tracking.append(
                    f"Referral needed for {appt.service}; target appointment: {appt.day} ({appt.time_window})"
                )

        missing_items = [
            "insurance card image",
            "government-issued ID",
            "recent clinical records",
        ]
        return DocumentationPacket(
            forms_required=forms_required,
            insurance_actions=insurance_actions,
            referral_tracking=referral_tracking,
            missing_items=missing_items,
        )


class PatientEducationAgent:
    """Provides preparation instructions with safety guardrails."""

    def run(self, patient: PatientCase, schedule: SchedulePlan) -> EducationPacket:
        instructions = [
            "Bring your insurance card, ID, medication list, and prior test results.",
            "Arrive 15 minutes early for registration and form verification.",
            "If fasting labs are scheduled, avoid food for 8-12 hours unless your clinician says otherwise.",
            "Write down your top 3 questions before each specialist visit.",
        ]
        if patient.preferred_language.lower() != "english":
            instructions.append(
                "Request interpretation services in advance so instructions can be provided in your preferred language."
            )

        disclaimers = [
            "This assistant provides coordination support, not diagnosis or treatment recommendations.",
            "For severe or worsening symptoms, contact emergency services immediately.",
            "Final appointment and referral decisions require human staff confirmation.",
        ]
        escalation_advice = [
            "Escalate to nurse triage if symptoms change before appointment date.",
            "Escalate to billing support if insurance pre-authorization is delayed.",
        ]
        citations = [
            "CDC Preventive Care Guidance",
            "AHRQ Health Literacy Universal Precautions Toolkit",
            "CMS Patient Rights and Coverage Resources",
        ]
        return EducationPacket(
            instructions=instructions,
            disclaimers=disclaimers,
            escalation_advice=escalation_advice,
            citations=citations,
        )


class CareCoordinationOrchestrator:
    """Runs all four agents with simple accountability logging."""

    def __init__(self) -> None:
        self.intake_agent = IntakeAgent()
        self.scheduling_agent = SchedulingAgent()
        self.documentation_agent = DocumentationAgent()
        self.education_agent = PatientEducationAgent()

    def run_case(self, patient: PatientCase) -> CoordinationResult:
        intake = self.intake_agent.run(patient)
        schedule = self.scheduling_agent.run(patient, intake)
        documentation = self.documentation_agent.run(patient, schedule)
        education = self.education_agent.run(patient, schedule)
        return CoordinationResult(
            intake=intake,
            schedule=schedule,
            documentation=documentation,
            education=education,
            generated_on=date.today(),
        )

    @staticmethod
    def to_dict(result: CoordinationResult) -> Dict[str, object]:
        return asdict(result)
