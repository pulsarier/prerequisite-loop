# prerequisite-loop

Can a new hire actually complete the onboarding checklist? Trace requirements from what the person has today, identify circular dependencies and check whether temporary access lasts long enough.

Install with **npx skills add pulsarier/prerequisite-loop --skill prerequisite-loop** or extract the release folder into your agent's skills directory. Ask the agent to audit a redacted checklist, cite the rules behind each dependency and compare proposed changes. Use symbolic resource names and omit actual access codes.

## Try the fictional onboarding flow

From the skill folder use Python 3.11+ with the standard library.

    python scripts/check.py examples/circular.json
    python scripts/check.py examples/valid.json
    python -m unittest -v

Email activation requires VPN. VPN requires a certificate. Certificate enrollment requires active email. A new hire starts with none of these.

The fictional help desk offers a second certificate route. Identity verification takes five minutes and certificate processing takes two more. The temporary code must remain valid through processing. VPN setup takes two minutes and email activation takes three.

| Sample | Expected outcome |
| --- | --- |
| [Circular](examples/circular.json) | Blocked by email, VPN and certificate dependencies |
| [Existing certificate](examples/existing.json) | Complete at minute 5 |
| [Missing badge](examples/missing.json) | Original loop plus an alternative requiring an unavailable badge |
| [Expired](examples/expired.json) | Code expires exactly when identity verification ends |
| [Too short](examples/too-short.json) | One minute of validity remains for a two-minute step |
| [Boundary](examples/boundary.json) | Certificate finishes at minute 7 and email at minute 12 |
| [Valid](examples/valid.json) | Code expires at minute 10 and email completes at minute 12 |

For this exercise extending the six-minute window by one minute makes the route feasible. The boundary case leaves zero margin for delays.

## Model a checklist

Copy an example. Set goal to a resource name, initial to an array of available resources and steps to an array of actions. Resource names match exactly. Each step needs a unique id, a needs array and one gives resource. All needs must be present. For alternatives add another step producing the same resource. Empty needs allow a step to start without inputs.

Use nonnegative integer minutes relative to the same starting instant. Optional duration and opens default to zero. Optional until limits the step. Start strictly before until and finish by until. For a temporary input put its deadline on every step that uses it. Omit until for an unrestricted window.

The checker repeatedly improves the earliest availability of each resource until no earlier result is possible. It returns one earliest plan for the goal. Blockers show representative dependency cycles, missing resources and windows that fail with available inputs. A cycle path follows the resource back to its requirements. Exit 0 means reachable, 1 means blocked and 2 means invalid input.

The model assumes parallel work, persistent reusable outputs and fixed durations. It cannot represent consumed codes, resource contention or revocation directly. Review those conditions manually. All examples run offline with fictional data.

MIT license
