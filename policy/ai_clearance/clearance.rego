package ai_clearance

# AI data clearance (plan 199): the level a model in a zone gets of a column.
# Twin of dibaso_common.security.clearance.ai_level; tests/contracts/test_ai_clearance_policy.py
# keeps the two in parity. Input: {"cases": [{"classification", "masking", "zone"}, ...]}.

import rego.v1

external := {
	"PUBLIC": "CLEAR",
	"INTERNAL": "CLEAR",
	"PERSONAL": "PLACEHOLDER",
	"CONFIDENTIAL": "AGGREGATE",
	"FINANCIAL_SENSITIVE": "AGGREGATE",
	"HR_SENSITIVE": "NONE",
}

level(column) := "NONE" if {
	withheld(column)
} else := "CLEAR" if {
	column.zone == "LOCAL"
} else := external[column.classification]

withheld(column) if column.masking == "HIDE"

withheld(column) if object.get(external, column.classification, "NONE") == "NONE"

levels := [level(column) | some column in input.cases]
