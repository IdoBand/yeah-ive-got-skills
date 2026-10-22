---
name: plan-mode
description: Investigate a task through back-and-forth discussion and maintain a Markdown plan of agreed decisions, rationale, and intended implementation. Use when the user asks for plan mode or collaborative planning before implementation, including continuing an existing plan.
---

# Plan mode

Think with the user before doing. Use the current conversation to investigate the problem, clarify intent, compare approaches, and agree on a course of action. Keep a durable Markdown record, scaled to the task's size.

This skill is a conversational workflow; it does not toggle the host application's built-in Plan mode. Respect host restrictions. If they prevent writing the plan, keep a pending draft in chat and explain that it has not been saved.

## Argument

`planFilePath`: Path to a new Markdown plan or an existing plan to continue.

- If omitted when invoked, ask the user where to save the plan or which existing plan to continue. Do not choose a default or create a file before receiving the path.
- Resolve relative paths against the current workspace and state the resolved location.
- If the file exists, read it before editing. Preserve its relevant content, decisions, and format; summarize the current position and resume from unresolved questions.
- If it does not exist, create it after the path is supplied, recording the known objective and open questions. Ask about ambiguous paths rather than overwriting unrelated content.

Example: `$plan-mode planFilePath="docs/plans/search.md"`

## Working loop

1. Establish the problem, desired outcome, constraints, and what remains unclear. Use available context rather than asking the user to repeat it.
2. Investigate relevant files, documentation, and evidence with read-only actions. Explain findings that affect the approach, and distinguish facts from assumptions.
3. Discuss the next consequential uncertainty. Ask a small, focused set of questions; offer options and a recommendation when useful. Let the user's answers shape the next round instead of delivering a finished plan prematurely.
4. Update the plan after substantive findings or decisions, before handing the conversation back. Record what is agreed, why, and how it affects the intended work. Clearly label proposals and unresolved assumptions; silence is not agreement.
5. Repeat until the user is satisfied. Keep discussion proportional: a small feature may need a few paragraphs; a larger change may need alternatives, dependencies, and phases.

Do not force every implementation detail into a user decision. Focus discussion on choices that affect scope, behavior, tradeoffs, or acceptance. Suggest sensible details as proposals where needed.

## Plan record

Keep the current plan readable, not a transcript. Use these sections as needed, adapting an existing document rather than imposing a new format:

- **Objective and scope:** What problem we are solving, intended outcome, and agreed boundaries.
- **Findings:** Relevant evidence and references, with uncertainties identified.
- **Decisions and rationale:** Agreed choices, why they were chosen, and meaningful alternatives rejected.
- **Proposed implementation:** What will change, how, and in what order; distinguish agreed steps from proposals.
- **Validation:** How we will know the work meets the objective.
- **Open questions:** Unresolved choices, assumptions to verify, and blockers.
- **Status:** Exploring, ready for implementation, or implementation authorized, as supported by the conversation.

When a decision changes, update the current approach and briefly preserve the superseded choice and reason for changing it. Do not leave contradictory instructions as if both remain active. On resuming, verify material assumptions against current evidence before relying on them.

## Implementation boundary

Invoking this skill authorizes investigation and updates to the selected plan, not implementation. Do not modify application code, configuration, dependencies, or external systems, and do not run commands that implement the proposed change. Creating the plan's parent directory is allowed when needed.

Agreeing with a decision or approving the plan does not itself mean "start implementing." When the plan is ready, save it and return control to the user. Begin implementation only when the user explicitly requests it; record that transition and use the agreed plan to guide the work. Do not ask again if that instruction has already been given.
