package ai_clearance

# AI data clearance (plan 199): the level a model in a zone gets of a column.
# Twin of dibaso_common.security.clearance.ai_level; tests/contracts/test_ai_clearance_policy.py
# keeps the two in parity. Input: {"cases": [{"classification", "masking", "zone", "released"}, ...]}.
# A column the tenant released is read by an external model as by a local one.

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
	opened(column)
} else := external[column.classification]

opened(column) if column.zone == "LOCAL"

opened(column) if column.released

withheld(column) if column.masking == "HIDE"

withheld(column) if object.get(external, column.classification, "NONE") == "NONE"

levels := [level(column) | some column in input.cases]
