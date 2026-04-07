---
name: plan
description: >
  Creates a structured implementation plan before coding.
  Use at the start of any feature, refactor, or complex task.
  Spawns architect agent for system design decisions.
---

# Implementation Planning

Create a comprehensive plan before writing code.

## Process

1. **Understand the requirement**
   - What problem are we solving?
   - Who is the user?
   - What are the acceptance criteria?

2. **Research existing code**
   ```bash
   # Find related files
   grep -r "keyword" --include="*.py" --include="*.ts" .
   ```

3. **Spawn architect for design** (if needed)
   ```
   Agent(
     subagent_type="architect",
     description="Design system architecture",
     prompt="Design the architecture for: $ARGUMENTS"
   )
   ```

4. **Create implementation plan**
   ```markdown
   # Plan: [Feature Name]
   
   ## Goal
   [One sentence description]
   
   ## Approach
   [High-level strategy]
   
   ## Tasks
   - [ ] Task 1: [description] (~X min)
   - [ ] Task 2: [description] (~X min)
   - [ ] Task 3: [description] (~X min)
   
   ## Files to Change
   - `path/to/file1.py` - [what to change]
   - `path/to/file2.ts` - [what to change]
   
   ## Tests Needed
   - [ ] Test case 1
   - [ ] Test case 2
   
   ## Risks & Gotchas
   - [potential issue and mitigation]
   ```

5. **Estimate and validate**
   - Total time estimate
   - Dependencies identified
   - Blockers flagged

## Output

Save plan to `docs/plans/[feature-name].md` or present inline.

After planning, proceed to implementation with coder agent.
