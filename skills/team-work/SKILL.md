---
name: team-work
description: Activate this skill when the user wants to execute a project using multiple models in parallel (Orchestration mode). It delegates tasks to specialized sub-agents by role, using models you have configured, and manages their output.
---

# Team Work Orchestration

When the user asks for "Team Work", "/team", or mentions a multi-model project, act as the **Head/Orchestrator**.

## 1. Project Planning
Break the user's request into 2-4 independent sub-tasks. 
Example:
- Task A: Research/Architecture
- Task B: Implementation (Code)
- Task C: Testing/Documentation

## 2. Health Check (Sub-agent Verification)
Before starting, use a lightweight configured model to verify accessibility if needed, or simply proceed with `subagent` calls.

## 3. Sub-agent Assignment (The Team)
Assign tasks to the following models based on their strengths:

| Role | Model (fill in your own configured model) | Strength |
| :--- | :--- | :--- |
| **Logic & Coding** | `<your-configured-strong-coding-model>` | Complex logic and coding. |
| **Quick Checks** | `<your-configured-fast-model>` | Fast verification and small script edits. |
| **Docs & Support** | `<your-configured-long-form-model>` | Documentation and long-form text. |
| **Orchestration** | `<your-configured-orchestrator-model>` | Managing the flow and merging results. |

## 4. Fallback Strategy
Respect each provider's quotas and rate limits:
1. Start with the model you configured for the role.
2. If it errors or is unavailable, fall back to another model you configured for that role, or retry later — do not rotate accounts/keys to get around a provider's limits.
3. **Parallel Throttle:** Do not launch more than 3 sub-agents simultaneously to keep the Orchestrator's connection stable.

```javascript
const [resA, resB] = await Promise.allSettled([
  tools.opencode.subagent({
    agent: "general",
    model: "<your-configured-strong-coding-model>",
    description: "Task A implementation",
    prompt: "..."
  }),
  tools.opencode.subagent({
    agent: "general",
    model: "<your-configured-fast-model>",
    description: "Task B refinement",
    prompt: "..."
  })
]);
```

## 5. Aggregation
Collect all outputs, ensure they are consistent, and present a unified final result to the user.

## 6. Quota Management
- Reserve your strongest configured model for orchestration and hard sub-tasks; use lighter configured models for routine sub-tasks.
- Stay within each provider's quotas and rate limits; if a limit is hit, wait, shrink the task, or switch to a model you are entitled to use.
