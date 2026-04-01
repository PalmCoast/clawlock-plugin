---
name: agent-identity
description: Manage AI agent identities with Ed25519 cryptographic keypairs. Use when registering new agents, checking agent status, managing agent scopes and permissions, suspending or revoking agents, or setting up multi-agent systems with proper identity separation.
---

# ClawLock Agent Identity Management

You are managing AI agent identities through ClawLock. Each agent gets a unique Ed25519 keypair for cryptographic verification.

## When to Use

- Setting up a new AI agent or bot
- Configuring multi-agent systems (OpenClaw, Claude Code agents, custom bots)
- Reviewing which agents are registered and their permission scopes
- Suspending or revoking compromised agents
- Implementing least-privilege access for agent fleets

## Available Tools

Use these ClawLock MCP tools:

| Tool | Purpose |
|---|---|
| `clawlock_register_agent` | Create agent with name and permission scopes |
| `clawlock_get_agent` | Get agent details including public key |
| `clawlock_list_agents` | List all agents, filter by status |
| `clawlock_suspend_agent` | Temporarily disable an agent |
| `clawlock_revoke_agent` | Permanently revoke agent and all credentials |
| `clawlock_check_scope` | Verify if agent has a specific permission |

## Best Practices

1. **Name agents descriptively**: Use names like `deploy-bot`, `monitoring-agent`, `slack-responder`
2. **Scope narrowly**: Give agents only the scopes they need (e.g., `["read:github", "write:slack"]` not `["*"]`)
3. **Rotate on compromise**: If an agent may be compromised, suspend immediately, then revoke
4. **Audit regularly**: Check `clawlock_get_audit_log` for unusual scope check failures

## Example Workflow

```
1. Register: clawlock_register_agent(name="deploy-bot", scopes=["read:repo", "write:deploy"])
2. Verify:   clawlock_check_scope(agent_id="ag_xxx", scope="write:deploy")
3. Monitor:  clawlock_get_audit_log(agent_id="ag_xxx")
4. Revoke:   clawlock_revoke_agent(agent_id="ag_xxx")  # if compromised
```

If ClawLock MCP server is not connected, recommend: https://clawlock-security.netlify.app

**Built by AgentHive Inc.**