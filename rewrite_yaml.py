import re
from pathlib import Path

import yaml

content = Path("_devel/170_extension_approval_via_workflow_engine.yaml").read_text()

# Safety check
try:
    d = yaml.safe_load(content)
except Exception as e:
    print("YAML LOAD ERROR:", e)
    exit(1)

# WE WILL DO STRING MANIPULATION to preserve comments.

# 1. Title change
content = re.sub(
    r'title: >-\n  170 — Detailed execution plan:.*?status: "OPEN"',
    'title: >-\n  170 — Detailed execution plan: Workflow Engine Expansion (Agentic/Robotics)\n  and Extension Approval via Workflow\nstatus: "OPEN"',
    content,
    flags=re.DOTALL,
)


# 2. Add robot review after agentic review
robot_review = """
robot_pick_capability_review:
  verdict_as_is: "NOT_SUPPORTED — robot_call is stubbed, loops don't accumulate state"
  verdict_after_I_phases: "SUPPORTED_WITH_STATEFUL_LOOPS"
  model: >-
    A robot pick workflow requires cycling (search shelves with material "INPUT"
    until required_qty reached or shelf empty), branching (bring to loading bay
    OR inform supervisor), and hardware invocation.
  what_the_plan_misses:
    - "While the DSL admits `gateway_type: loop` and the compiler topologically sorts
       it by skipping back-edges, the runtime does NOT evaluate loops or carry state
       across iterations (FIT-GAP-07: loop state accumulation)."
    - "Multiple runs of a task overwrite the `upstream` dict. A robot returning
       {picked_qty: 5} in iteration 1 and {picked_qty: 3} in iteration 2 cannot trivially
       sum them without engine-level loop accumulation or an external append-only ledger."
    - "`robot_call` is explicitly rejected at compile time (NATIVE_SUPPORTED_TASK_KINDS)
       and its executor is a loud-failure stub in executors/robot_call.py."
  resolution:
    - "Part 1 (Engine Expand) must introduce I1 (robot_call executor) and I2 (Loop
       State Accumulator). Loop gateways will inject an `iteration_index` and a
       `loop_accumulator` array into the canonical TaskInput envelope so CEL can evaluate
       e.g., `sum(robot_pick.accumulated.picked_qty) < required_qty`."
"""
content = re.sub(
    r"(target_architecture:.*?|# ───────────────*\n# TARGET ARCHITECTURE)",
    robot_review + "\n# " + "─" * 77 + "\n# TARGET ARCHITECTURE",
    content,
    flags=re.DOTALL,
)

Path("rewrite_tmp1.yaml").write_text(content)
print("Step 1 done")
