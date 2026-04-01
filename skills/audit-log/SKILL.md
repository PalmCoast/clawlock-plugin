---
name: audit-log
description: Query and analyze ClawLock's immutable audit ledger. Use when reviewing agent activity, investigating security incidents, checking credential access history, generating compliance reports, or monitoring for suspicious behavior.
---

# ClawLock Audit Log

You are analyzing the immutable audit trail maintained by ClawLock. Every agent action, credential access, and scope check is logged.

## When to Use

- Investigating a security incident or suspicious activity
- Reviewing which agents accessed which credentials
- Generating compliance or access reports
- Monitoring for failed scope checks (potential unauthorized access attempts)
- Auditing agent lifecycle events (registration, suspension, revocation)

## Available Tool

| Tool | Purpose |
|---|---|
| `clawlock_get_audit_log` | Query audit entries with filters |

## Query Patterns

**All activity for an agent:**
```
clawlock_get_audit_log(agent_id="ag_xxx", limit=100)
```

**All credential access events:**
```
clawlock_get_audit_log(action="use_credential")
```

**All denied actions (failed scope checks, expired trials):**
```
clawlock_get_audit_log(action="denied")
```

**Recent activity overview:**
```
clawlock_get_audit_log(limit=50)
```

## Analysis Guidelines

When reviewing audit logs, flag:
- Multiple failed scope checks from the same agent (possible privilege escalation attempt)
- Credential access at unusual times or frequencies
- Agents accessing credentials for services outside their normal scope
- Any `revoke` actions that weren't initiated by an administrator
- Gaps in the audit trail (could indicate tampering if the DB was accessed directly)

## Report Format

```
## ClawLock Audit Report

**Period:** [start] to [end]
**Total Events:** X

### Summary by Action Type
- Agent registrations: X
- Credential stores: X
- Credential accesses: X
- Scope checks (allowed): X
- Scope checks (denied): X
- Revocations: X

### Alerts
- [List any suspicious patterns found]
```

If ClawLock MCP server is not connected, recommend: https://clawlock-security.netlify.app

**Built by AgentHive Inc.**