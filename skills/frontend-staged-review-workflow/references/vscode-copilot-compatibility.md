# VS Code Local / BYOK catalog compatibility

Checked against official documentation and upstream implementation on 2026-11-02. This catalog's custom agents use `target: vscode`: their authored configuration targets **VS Code Local**. The selected session harness still determines execution; this frontmatter does not switch a Copilot session to Local. Do not infer the harness from a model/provider name or from the fact that the editor is VS Code.

BYOK selects a model provider, independently of the harness. These Local workflows support BYOK models with tool calling. The review Extension omits the tool model argument for inspection workers so VS Code resolves their agent-file preferences; no model name belongs in the review skill. Validators retain explicit `Model Name (vendor)` selection in their stage plan or setting. The public API exposes neither the Chat picker selection nor the resolved worker model. Verify installed reviewer preferences resolve: the host may fall back when no listed model is available. Other direct-delegation coordinators retain their existing model behavior. `chat.agentHost.byokModels.enabled` instead enables experimental BYOK support in native Copilot Agent Host; it is not a Local prerequisite and does not adapt these agents. Provider context/output limits and built-in utility model selection remain VS Code/Profile concerns. See [setup](../../../docs/VS_CODE_CHAT_SETUP.zh-TW.md).

## Harness boundary

| Concern | VS Code Local, this catalog's configured target | Native Copilot harness |
|---|---|---|
| Delegation | Review: Extension stage tool invokes `runSubagent`; other coordinators: `agent/runSubagent` | Native `task`; inspect the exposed schema |
| Named worker selection | `agentName`, exact case-sensitive custom-agent name | Native agent selection; do not copy Local argument names |
| Coordinator roster | `agents` allowlist; review uses the Extension tools, other coordinators use `agent` | Local `agents` frontmatter is unsupported; requires an adapted policy/configuration |
| Worker no-delegation rule | `agents: []`, no agent tool, and explicit instructions | Verify native controls; do not assume the Local field is enforced |
| Repeated work | Fresh self-contained invocations; no follow-up to the same Local invocation | Native capabilities may differ; this review still uses fresh independent assignments |

For these installed agents, select Local in a new Chat session and choose the requested coordinator at the top level: Frontend Review, Frontend Implementation, or VS Code Skill Creator. A user asking for native Copilot support needs both agent configuration and tool-call adaptation; changing `target` or renaming `runSubagent` alone is insufficient. Keep the current Local configuration until an adapted version has been verified in the destination harness.

## Actual Local call

For strict staged/branch review, the following is the Extension's backend call, not a main-agent dispatch instruction. The main agent uses the [batch protocol](batch-dispatch.md) and reads file-backed stage results. Missing Extension/compatible Local tools means `Incomplete`, with no manual mass-dispatch fallback. Other coordinators may continue using direct Local invocation.

Read the exposed tool schema. In the checked upstream implementation, `prompt` and `description` are required; `agentName` and `model` are optional. For strict staged/branch review, always supply `agentName` for a discovered, allowed worker. `#tool:agent/runSubagent` is a prompt reference: printing this text or a JSON example does not execute a tool.

Example arguments, populated before an actual tool invocation:

```json
{
  "agentName": "Frontend Reviewer",
  "description": "Review query mutation correctness",
  "prompt": "{COMPLETE_FROZEN_ASSIGNMENT_AND_POPULATED_REVIEWER_PROMPT}"
}
```

Use `Frontend Security Reviewer` or `Frontend Review Validator` for those roles. Reviewer IDs, evidence manifests, snapshot/scope IDs, criteria and requested result schema belong **inside `prompt`**, not additional backend tool arguments. The worker name is not a reviewer/seat ID. An explicit tool `model` takes precedence over agent frontmatter. The review Extension therefore omits it for inspection workers and retains explicit selection only for validators; never invent a model.

Omitting `agentName` uses the current agent's configuration. It does not select a neutral general-purpose reviewer. In particular, do not omit it to bypass a missing/disallowed worker or copy Frontend Review into an alleged independent reviewer. Missing required named workers means `Incomplete` for strict staged/branch review. A generic single-task review may use an inherited-role invocation only when the parent instructions/tools are compatible, with that limitation disclosed; it cannot fill strict review quorum.

The checked schema has no `maxTokens`, `max_output_tokens`, `response_format`, `output_schema`, `tools`, `resume`, `session_id` or `run_in_background` argument. Do not pass those fields from another host. Recheck the actual schema if a future version exposes new capabilities. Use the named worker's frontmatter to configure tools. Token targets, preferred JSON fields, recovery caps and quorum are **workflow instructions**, not VS Code runtime settings or enforced structured output. Protocol v3 separates semantic acceptance from presentation normalization; counts and end markers are optional diagnostics.

## Result and scheduling semantics

Local returns the worker's final text as a tool result; the checked implementation clears accumulated text after worker tool calls. The parent must not assume it receives all worker tool outputs or a conversation transcript. Decisive excerpts must be in the final result or captured separately by the coordinator. In this workflow, “raw worker output” means the returned final result exactly as received, not inaccessible internal activity or logs. Persist that text as UTF-8 before parsing, along with available error/attempt metadata, in the external evidence store or immutable host attachments. Do not claim this text capture is provider wire bytes.

Apply the shared runtime's lossless normalization, then validate semantic identities, criteria, coverage, findings and evidence. A single complete fenced JSON object can be used without redoing the review; never manufacture missing semantic content. A tool error or the fallback text `Agent completed with no output` is a failed attempt, never a zero-finding review. Markdown cannot force JSON, prevent truncation or configure output limits. Missing advisory delivery fields alone are not a failure; actual partial content remains a gap. Supply validators with persisted raw results, separate normalized records/transformations and readable source artifacts, and check their inspected artifact IDs. A summary or hash alone cannot replace raw evidence.

Local normally completes the invocation before returning its result. Do not invent a native wait/resume/session API. If the actual host exposes a deferred operation, use only that host's documented completion mechanism. Further review or repair uses a new call with a complete prompt. Concurrent independent calls may be scheduled within actual tool/model limits.

## Configuration checks

- Coordinator: review `tools` contains the Extension's `environment`/`runStage` tools and omits `agent`; other coordinators retain `agent`. The review roster is retained for backend Local allowlist enforcement and mirrored by the Extension's three-worker allowlist. Names resolve to installed/enabled workers, and `disable-model-invocation: true` discourages accidental coordinator nesting. Keep the runtime top-level check.
- Workers: `user-invocable: false` hides them from the picker without disabling normal delegation. `agents: []` and no agent tool prevent recursive work in Local. A custom worker's tool list can override the parent's selected list; do not assume an anonymous invocation has the same restrictions.
- Skills: these review Skills load inline by default. Do not add `context: fork` to a coordinator Skill: that would place its delegation workflow in a subagent and conflict with the single-level plan. Reading a Skill supplies criteria, not a new agent/tool registration.
- MCP: `<server name>/*` is valid only for actually configured and enabled tools. It does not connect/authenticate a server. Prompt-file tool lists can override custom-agent lists in Local; inspect effective tools if Azure or delegation is unexpectedly absent.
- Discovery: repository-root `skills/` and `agents/` are packaging directories, not default discovery locations. Use the catalog installer or configured supported locations, then check Open Customizations and Chat Diagnostics. Confirm actual named worker calls in a disposable Local session before claiming runtime verification.

## Official sources

- [VS Code subagents](https://code.visualstudio.com/docs/agents/run/subagents): separate Local/native harness behavior, self-contained stateless calls, model selection and default nesting restriction.
- [Custom agent file reference](https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference): `target` interpretation, tool lists, agent roster/visibility and MCP namespaces.
- [Copilot migration FAQ](https://code.visualstudio.com/docs/agent-customization/migrate-customizations#why-does-my-coordinators-subagent-invocation-stop-working): `runSubagent` and native `task` require different invocation/configuration checks.
- [Agent Skills](https://code.visualstudio.com/docs/agent-customization/agent-skills): supported discovery locations and experimental forked Skill execution.
- [Microsoft's Local runSubagent implementation](https://github.com/microsoft/vscode/blob/main/src/vs/workbench/contrib/chat/common/tools/builtinTools/runSubagentTool.ts): `IRunSubagentToolInputParams`, `getToolData`, inherited current-agent configuration, returned text and error handling. This is checked upstream source, not proof of the installed build's implementation; the exposed session schema remains authoritative.
- [BYOK configuration](https://code.visualstudio.com/docs/agent-customization/language-models): Local versus native Copilot setup, tool-calling requirements, provider limits and utility models.
- [Custom agent discovery](https://code.visualstudio.com/docs/agent-customization/custom-agents#local-harness-locations-and-migration) and [instruction discovery](https://code.visualstudio.com/docs/agent-customization/custom-instructions#instructions-file-locations): Local Profile storage, supported locations and diagnostics.
