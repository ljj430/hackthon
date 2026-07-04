from __future__ import annotations

import json
from dataclasses import asdict

from copilot import CareCoordinationOrchestrator, PatientCase


def build_sample_case() -> PatientCase:
    return PatientCase(
        patient_id="P-1001",
        age=54,
        preferred_language="English",
        insurance_plan="HMO Silver",
        symptoms=["fatigue", "chest pain on exertion"],
        requested_specialties=["cardiology", "endocrinology"],
        availability=["Tuesday afternoon", "Thursday afternoon"],
        location="Downtown Clinic Network",
        accessibility_needs=["wheelchair access"],
        urgency="urgent",
        existing_referrals=["endocrinology"],
    )


def main() -> None:
    patient_case = build_sample_case()
    orchestrator = CareCoordinationOrchestrator()
    result = orchestrator.run_case(patient_case)
    print(json.dumps(asdict(result), indent=2, default=str))


if __name__ == "__main__":
    main()
