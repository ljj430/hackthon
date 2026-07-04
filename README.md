# hackthon

Proof-of-concept implementation for **Group 6: Medical Appointment Coordination**.

## What is included

This prototype contains four coordinated agents:

1. **IntakeAgent**
   - captures patient constraints, risk flags, and required services
2. **SchedulingAgent**
   - creates an appointment sequence that prioritizes primary care and lower wait time
3. **DocumentationAgent**
   - prepares forms, referral tracking, and insurance action items
4. **PatientEducationAgent**
   - gives preparation instructions with safety disclaimers and escalation guidance

An orchestrator runs all agents and returns a single coordination result for demo purposes.

## Run the demo

```bash
python3 run_demo.py
```

The script prints a JSON workflow output showing:

- intake analysis
- appointment plan
- documentation packet
- patient education packet

## Responsible AI controls represented in this POC

- **Privacy by design**: no direct PHI logging beyond demo-safe identifiers
- **Medical safety**: explicit non-diagnostic disclaimers and human review requirements
- **Equity**: fairness notes preserve language/accessibility constraints in scheduling
- **Accountability**: orchestrator keeps a structured trace of all agent outputs
