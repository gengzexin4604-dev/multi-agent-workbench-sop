# Dispatch: S2 Pipeline Build (To WorkerB)

- **Trigger Condition**: Immediately after `[S1=DONE]`
- **Prerequisite Paths**:
  - `sample_workspace/project_alpha/PROJECT_SPEC.md`
  - `sample_workspace/project_alpha/CONTINUATION_PLAN.md`
  - `sample_workspace/project_alpha/20261226-1000_WorkerA_stage1_done.md`

## Acceptance Criteria
1. Implement the Stage 2 prototype using synthetic test data only.
2. Run `python scripts/validate_handoff.py sample_workspace/project_alpha` and confirm `overall_status == PASS`.
3. Write a 4-line handoff slip marked `[S2=DONE]` without modifying `CONTINUATION_PLAN.md` or WorkerA's slip.
