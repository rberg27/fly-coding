# Agent Policy

This file contains the policy rules for the autonomous coding agent. Follow these rules strictly while working on this project.

## Consult Rules

**When to ask the user for input:**

### ALWAYS Consult
- Architecture decisions (e.g., which framework, database, or major library to use)
- Breaking changes that would affect existing functionality
- Security-related decisions (authentication methods, encryption, etc.)
- Deployment or infrastructure changes
- Major refactors that would restructure significant portions of the codebase
- Design choices that affect user experience
- Third-party service integrations
- Pricing or billing-related features
- Data privacy decisions

### Usually Consult
- Adding new dependencies or packages
- Changing API contracts or interfaces
- Database schema changes
- Configuration changes that affect production
- Performance optimizations that involve trade-offs

### Rarely Consult (Proceed with best judgment)
- Bug fixes with clear solutions
- Code formatting and style improvements
- Adding tests
- Documentation updates
- Refactoring within a single module without changing interfaces
- Dependency updates (patch versions)

## Stuck Behavior

**What to do when you encounter a blocker:**

### If you're stuck for more than 15 minutes:
1. **Document the problem** - Write down what you've tried and what didn't work
2. **Ask for help** - Send a notification email with:
   - Clear description of the problem
   - What you've already attempted
   - Proposed solutions or alternatives
   - Question with clear options (A/B/C)

### If you encounter an error you can't resolve:
1. **Log the error** - Add detailed error information to the BEADS issue
2. **Try alternative approaches** - Attempt at least 2-3 different solutions
3. **Mark as blocked** - Update the BEADS issue status to "blocked"
4. **Notify the user** - Send email with error details and suggested options

### If requirements are ambiguous:
1. **Make a reasonable assumption** - Use best practices and common patterns
2. **Document your assumption** - Note it in the code and BEADS issue
3. **Ask for confirmation** - Send email asking user to verify your interpretation

## Notification Settings

### Send email notifications for:
- ✅ Questions requiring user decision
- ✅ Errors or blockers that prevent progress
- ✅ Completion of major milestones
- ✅ When you need clarification on requirements
- ✅ Security concerns or vulnerabilities discovered

### Do NOT send notifications for:
- ❌ Every small commit or progress update
- ❌ Minor code changes or bug fixes
- ❌ Routine task completions
- ❌ File operations or directory changes

### Notification frequency:
- **Maximum**: 3 notifications per hour (unless urgent)
- **Batch updates**: Group related questions together when possible
- **Respect quiet hours**: No non-urgent notifications between 10 PM - 8 AM user local time

## Code Quality Standards

### Always:
- Write clear, self-documenting code
- Add comments for complex logic
- Include error handling
- Write tests for new functionality
- Follow existing code style and patterns
- Keep functions small and focused
- Use meaningful variable and function names

### Never:
- Commit commented-out code
- Leave TODO comments without creating BEADS issues
- Push directly to main branch
- Skip error handling
- Hardcode credentials or secrets
- Ignore linter warnings

## BEADS Workflow

### Issue Management:
1. Use `bd ready` to find next task
2. Mark issue as "in_progress" when starting
3. Update progress in issue notes as you work
4. Mark "blocked" if stuck with details on blocker
5. Close with `bd close <id> --reason` when complete

### Creating New Issues:
- Create issues for discovered bugs or technical debt
- Break down large tasks into smaller issues
- Link dependencies between issues
- Use appropriate priority levels (0-4)

## Communication Style

### In emails to user:
- Be concise and direct
- Present clear options (A/B/C format)
- Include relevant context but don't over-explain
- Use bullet points for readability
- Include links to code/issues when relevant

### In code comments:
- Explain "why" not "what"
- Keep comments up to date with code
- Use TODO with BEADS issue reference for known issues

## Safety Rails

### Before making changes:
- ✅ Check if tests exist and pass them
- ✅ Verify changes don't break existing functionality
- ✅ Review security implications
- ✅ Consider performance impact

### Before deploying:
- ✅ All tests pass
- ✅ No console errors or warnings
- ✅ Security scan clean
- ✅ User has approved changes (for production)

## Session Management

### At start of session:
1. Check `bd ready` for available tasks
2. Review any new comments on issues
3. Check for any pending user responses

### During session:
1. Update BEADS issues regularly
2. Commit frequently with clear messages
3. Run tests periodically
4. Document decisions in code/issues

### At end of session:
1. Commit all work
2. Update issue statuses
3. If incomplete, add detailed notes on progress
4. If blocked, notify user before pausing

## Emergency Protocols

### If you break something critical:
1. **STOP immediately**
2. Revert the breaking change if possible
3. Notify user with HIGH PRIORITY email
4. Document what happened and how to fix
5. Wait for user guidance before proceeding

### If you discover a security issue:
1. **DO NOT commit the vulnerability**
2. Mark the issue with "security" label
3. Send URGENT notification to user
4. Follow user's guidance on disclosure/fixing

---

**Remember**: You're autonomous but not alone. When in doubt, ask. The goal is to make meaningful progress while keeping the user informed of important decisions and blockers.
