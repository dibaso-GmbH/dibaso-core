# Skill: Lessons-Learned Discipline

**Scope:** ALL agent interactions.

## Core Rules

- **Always Log Errors:** If a design defect, hallucination, or contradiction is found, APPEND an entry to `LESSONS_LEARNED.md`.
- **Pre-flight Check:** ALWAYS read the top 5-10 entries of `LESSONS_LEARNED.md` before starting a complex task.
- **Append-Only:** NEVER delete or silently edit past entries.

## Entry Format (MANDATORY)

Add to the TOP of the `## Entries` section:

```markdown
### YYYY-MM-DD — <short title>

- **Author:** <agent context>
- **Task:** <one sentence description>
- **Artifact(s):** <relative markdown links to files>

#### What was wrong
1. <Concrete defect>

#### Why it happened
1. <Root cause>

#### Impact if shipped
- <Consequence>

#### What will be done better next time
1. <Actionable, checkable rule>

#### Repo guardrails added
- <Link to test/lint/skill, or "TODO #NNNN">
```

Do NOT log typos or minor refactors. ONLY log architectural / structural defects or bad assumptions.
