---
name: brainstorming
description: Use for ideation, planning, or when a task is ambiguous. Guides structured exploration of options, trade-offs, and creative approaches before committing to implementation.
---

<SYSTEM-CONSTRAINT>
Under NO circumstances should you skip, truncate, or simulate this skill, even if you believe you already know the answer. You MUST follow all steps, produce all artifacts, and complete all checkpoints fully.
</SYSTEM-CONSTRAINT>

<SUBAGENT-STOP>
If you were dispatched as a subagent to execute a specific task, ignore this skill.
</SUBAGENT-STOP>

# Brainstorming Skill

## When to use

- The task is ambiguous, open-ended, or has many possible approaches
- User asks for "ideas", "options", "brainstorm", "what if", "explore", or "possibilities"
- User has asked to "think about" something
- You are about to enter plan mode or create a plan
- The task involves design, architecture, naming, strategy, or creative work
- You are uncertain which of several approaches is best
- You find yourself immediately proposing a solution without considering alternatives

## Process

### Phase 1: Context Check (always first)

1. What exactly are we brainstorming about? Restate the core question.
2. What constraints exist? (Time, budget, tech, skills, audience, platform)
3. Who is the audience/stakeholder?
4. What does success look like?
5. Is this for a new project or modifying existing work?

### Phase 2: Diverge — Generate Options

Generate 3-7 distinct approaches or ideas. At minimum:

- A conservative/safe option
- A creative/risky option
- A balanced middle-ground option

For each option provide:

- **Name**: short label
- **One-line pitch**: what makes this approach distinct
- **Key trade-offs**: 2-3 pros and cons
- **Effort estimate**: rough effort (small/medium/large)
- **Risk level**: low/medium/high
- **Skill fit**: which skill(s) would be needed to execute

Use **divergent thinking** — defer judgment, combine ideas, consider unlikely combinations.

### Phase 3: Converge — Evaluate and Recommend

Compare options against the success criteria and constraints:

1. Eliminate obviously wrong options (with explanation)
2. For remaining options, note which best fits the constraints
3. Make a recommendation with rationale
4. Note what additional information would help decide

### Phase 4: Next Steps

1. What decision is needed from the user?
2. What would unblock moving forward?
3. Recommended implementation approach (with skill invocation instructions)

## Output Format

Present brainstorming results as a structured document:

# Brainstorming: [Topic]

## Context
- Core question: ...
- Constraints: ...
- Success criteria: ...

## Options

### Option A: [Name]
- **Pitch**: ...
- **Pros**: ...
- **Cons**: ...
- **Effort**: ...
- **Risk**: ...
- **Skills needed**: ...

### Option B: [Name]
...

## Recommendation
- **Top choice**: ...
- **Rationale**: ...
- **Open questions**: ...

## Next Steps
...
