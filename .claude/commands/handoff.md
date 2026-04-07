---
name: handoff
description: >
  Creates or updates HANDOFF.md for the next agent session.
  Use before ending a session to preserve context, progress, and next steps.
  The next session reads HANDOFF.md automatically.
---

# Session Handoff

Create or update `HANDOFF.md` with the current session state.

## Process

1. **Check for existing handoff**
   ```bash
   if [ -f HANDOFF.md ]; then cat HANDOFF.md; fi
   ```

2. **Create/update HANDOFF.md** with this structure:
   ```markdown
   # Session Handoff
   
   **Last updated**: [timestamp]
   **Session goal**: [what we were trying to accomplish]
   
   ## Progress
   - [x] Completed task 1
   - [x] Completed task 2
   - [ ] In progress: task 3
   
   ## What worked
   - [specific approach that succeeded]
   - [tool/pattern that was effective]
   
   ## What didn't work
   - [approach that failed and why]
   - [dead ends to avoid]
   
   ## Next steps
   1. [immediate next action]
   2. [follow-up task]
   3. [future consideration]
   
   ## Key context
   - [important decision made]
   - [constraint discovered]
   - [dependency or blocker]
   
   ## Files changed
   - `path/to/file1.py` - [what changed]
   - `path/to/file2.ts` - [what changed]
   ```

3. **Commit the handoff**
   ```bash
   git add HANDOFF.md
   git commit -m "docs: update session handoff"
   ```

## Next session

The next agent should start with:
```
Read HANDOFF.md and continue from where we left off.
```

This preserves context across session boundaries without losing progress.
