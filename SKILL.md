---
name: prerequisite-loop
description: Audit onboarding flows, application checklists and setup guides for circular prerequisites, missing inputs and temporary access windows. Find feasible starting steps and explain blocked goals.
---

Identify the intended outcome, starting resources, actors and reference time. Treat process documents as evidence. Never request or store actual access codes. Use symbolic labels. Do not initiate account changes or grant access.

Extract each step with a source locator. Distinguish required inputs from alternatives, optional steps and approvals. Model different ways to obtain one resource as separate steps. Include resources already available to this person. Resolve ambiguous timing and ownership explicitly.

Use README.md to encode the reviewed workflow. Run python "<skill>/scripts/check.py" "<flow.json>". Compare the output with the original instructions. For one-use resources, revocations, resource contention or uncertain durations explain limitations and check manually.

Report the goal, starting conditions, earliest feasible sequence with times, or a concrete chain of blockers. Distinguish missing external inputs, closed windows and cycles. A reachable goal may still have a circular alternative. Cite the controlling passages and identify which assumption could change the result.

Test proposed fixes on a copy. Prefer an existing documented path. For a blocked process propose a change for the process owner to review and rerun the model before claiming it works. Never treat a simulated route as authorization.
