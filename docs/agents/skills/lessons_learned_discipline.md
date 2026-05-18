# Skill — Lessons-Learned Discipline

## Purpose

Make every non-trivial AI error in this repository visible, attributable,
and convertible into a guardrail. The mechanism is a single
append-only file: [LESSONS_LEARNED.md](../../../LESSONS_LEARNED.md) at
the repo root.

This skill applies to **every** Copilot interaction in this repo, not
just to ones explicitly about lessons-learned.

## When you MUST add an entry

You (the assistant) must add a new entry to `LESSONS_LEARNED.md`
before ending the session, if any of the following happened during the
session:

1. A plan, design doc, or code change you produced was reviewed and a
   structural defect was identified (by the user, a critique pass, or
   a competing AI plan).
2. You hallucinated a schema, file path, function signature, or
   invariant that turned out not to exist.
3. You contradicted yourself between iterations of the same artifact
   (e.g. v2 said X, v3 said not-X, both shipped in the same file).
4. You followed a pattern from another stack/framework instead of the
   one this repo already documents.
5. The user explicitly asks for a lessons-learned entry.

You do **not** need an entry for: typos, formatting fixes, minor scope
clarifications, or single-step bug fixes where there was no design
defect.

## When you may skip

- The error is genuinely trivial (typo, off-by-one in a literal).
- The artifact never left a working branch and the user actively
  declines an entry.

If in doubt, add the entry. Cheap to write, valuable to read.

## Entry schema (mandatory)

Every entry is a markdown subsection of `LESSONS_LEARNED.md` under
`## Entries`, with this exact structure:

```markdown
### YYYY-MM-DD — short title

- **Author:** which assistant (e.g. "Copilot/Claude session",
  "ChatGPT plan", "human review").
- **Task:** one sentence describing the work being attempted.
- **Artifact(s):** markdown links to the files / plans / commits where
  the defect appeared.

#### What was wrong
Numbered list. Concrete, not abstract. Each item names the defect.

#### Why it happened
Numbered list aligned 1:1 with "What was wrong". Each item names a
root cause (assumption, missed file, convenience over correctness,
pattern transfer, append-only revision, missing consistency pass, …).

#### Impact if shipped
Bullet list of the production / review consequences.

#### What will be done better next time
Numbered list aligned 1:1 with the defects. Each item is a concrete,
checkable rule the next assistant can apply.

#### Repo guardrails added
Markdown links to the skill doc / lint test / CI check / pre-commit
hook that now enforces each rule. If a guardrail is not yet
implemented, write "TODO #NNNN" with a tracking note.
```

The three "aligned 1:1" lists exist so that a reviewer can read
across them like a table.

## Authoring rules

1. **Be specific.** "I made a wrong assumption" is useless. "I assumed
   `audit.event_log.object_id` was a FK; it is `TEXT`" is useful.
2. **Name the file.** Every defect cites the exact artifact path. Use
   workspace-relative markdown links.
3. **Root cause, not symptom.** "Plan was contradictory" is a
   symptom; "I appended fixes in an annex instead of editing the
   affected section" is a root cause.
4. **Make the future rule checkable.** "Be more careful" is not a
   rule. "Read the table's migration file before referencing its
   constraints" is.
5. **Link guardrails or admit TODO.** If you cannot land a guardrail
   in this session, write `TODO #NNNN` and open an issue.

## Append-only contract

- Never delete past entries.
- Never edit past entries except to add a `[superseded by → link]`
  note when a later entry replaces the lesson.
- New entries go at the **top** of `## Entries` (most-recent-first).
- Date format is `YYYY-MM-DD`, UTC.

## How to use existing entries

At the start of any non-trivial planning session, scan the top 5–10
entries of `LESSONS_LEARNED.md`. If your task touches an area where a
past entry warns about a pitfall, address that pitfall explicitly in
your output (e.g. cite the entry, state how you avoided the defect).

## Examples of qualifying errors

- Putting framework code in an examples-only library.
- Treating an append-only history table as a FK child of a business
  entity.
- Using an empty payload as a sentinel for "reset to default".
- Designing a single-role gate when the documented auth model is
  per-permission.
- Adding contract prose that references a field never defined in the
  contract section.

## Examples of non-qualifying errors

- Renaming a variable for clarity.
- Fixing a typo in a comment.
- Reordering imports.

## Cross-references

- [.github/copilot-instructions.md](../../../.github/copilot-instructions.md)
  — "Lessons learned" section makes this skill mandatory.
- [docs/agents/skill_registry.md](../skill_registry.md) — lists this
  skill.
- [LESSONS_LEARNED.md](../../../LESSONS_LEARNED.md) — the file itself.
