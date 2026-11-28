# Ubuntu VS Code Chat / Copilot BYOK 安裝與驗證

這份安裝與驗證流程適用於 **VS Code Local harness**；本套件的 `target: vscode` 只控制 agent 檔案的解讀格式，不會把原生 Copilot session 切換成 Local。請先在新 Chat session 選取 Local。若要使用新版 Copilot harness，需連同 agent 設定與原生 `task` 呼叫方式一起調整；見[相容性核對](../skills/frontend-staged-review-workflow/references/vscode-copilot-compatibility.md)。

## 安裝位置

本安裝器將三個 runtime 目錄合併到 `~/.copilot` 作為 catalog 儲存位置；安裝不會選擇 session harness，也不會修改 VS Code Profile 的發現位置設定：

```text
~/.copilot/
├── skills/
├── agents/
├── instructions/
└── hooks/          # 本專案刻意不提供全域 hook
```

執行：

```bash
bash scripts/install-vscode-chat.sh --dry-run
bash scripts/install-vscode-chat.sh
```

預設安裝 28 個 core Skills，以降低每次 session 的 skill discovery context。只有確實需要全部 specialist Skills 時才使用：

```bash
bash scripts/install-vscode-chat.sh --skills all
```

安裝器會安裝所選 profile、移除本 catalog 擁有但不屬於該 profile 的 Skill，並清理明列退役的 Skill 目錄與 Agent 檔案；其他名稱的個人自訂內容、VS Code 設定與 BYOK credentials 都會保留。

Skills 的 `~/.copilot/skills` 是官方支援位置。Local 在 UI 建立的個人 agents／instructions 則可存於 Profile storage；不能只看到檔案已複製就視為載入成功。現行上游來源也會搜尋 `~/.copilot/agents`、`~/.copilot/instructions`，實際仍以目標版本的 Open Customizations／Diagnostics 為準。若未出現，將安裝位置加入該 Profile 的 `chat.agentFilesLocations`、`chat.instructionsFilesLocations`，或使用 Local 的 Customizations UI／專案 `.github/agents`、`.github/instructions`；使用 `--target` 自訂路徑時尤其需要確認。避免在多處保留同名 agents。

## VS Code 設定

BYOK Provider 與模型設定仍屬於目前的 VS Code Profile；不要搬入 `~/.copilot`。Ubuntu 預設 Profile 使用：

```text
~/.config/Code/User/chatLanguageModels.json
~/.config/Code/User/settings.json
~/.config/Code/User/prompts/*.prompt.md
```

命名 Profile 則位於 `~/.config/Code/User/profiles/<profile-id>/`。在該 Profile 的 `settings.json` 檢查：

```json
{
  "chat.subagents.allowInvocationsFromSubagents": false
}
```

- 本 catalog 的 Skills 使用標準 inline 載入，不依賴實驗性的 `context: fork`。
- 本套件的 coordinator 直接建立 worker subagents，不需要 nested subagents，因此預設保持 `false`。
- BYOK 模型必須支援 tool calling，才能使用檔案、terminal、Skill 與 `agent/runSubagent`。
- 使用 **Chat: Manage Language Models** 加入 provider／endpoint，再於 Local session 選取模型。自訂 endpoint 的 `toolCalling`、`maxInputTokens`、`maxOutputTokens` 必須符合實際模型；修改 Skill 內的 token 目標不會改變 provider 限制。未另外指定模型時，BYOK workers 延用主模型。
- `chat.agentHost.byokModels.enabled` 是讓支援的 BYOK 模型出現在原生 Copilot Agent Host 的實驗性開關，**不是 Local 的必要設定**；開啟它也不會讓這套 Local agents 自動相容原生 Copilot。
- 若未登入 GitHub 且需要標題、SCM commit message 等內建 utility 功能，另外設定 `chat.utilityModel`／`chat.utilitySmallModel`；它們與手動執行本套件的 commit-message Skill 是不同流程。BYOK 不提供需要 Copilot 服務的 semantic search／inline completions，必要時使用可用的文字搜尋工具。

本 catalog 不建立 Prompt files：原本的多步 workflow 已依語意轉成 Agent Skill 與 custom agent，而不是依賴非官方的 `.workflow.md`。也不提供全域 Hook，避免在所有 Repository 無條件執行語言或 package-manager 特定命令。

## 驗證載入

1. 重新載入 VS Code 視窗。
2. 新建 **Local** session，選取已設定的 BYOK 模型；執行 **Chat: Open Customizations**，確認 Skills、Agents、Instructions 均出現且來源路徑正確。
3. 在 Chat 視窗開啟 **Diagnostics**，確認沒有 invalid name、frontmatter 或 missing resource 錯誤。
4. Review coordinator 需先安裝 [Frontend Review Dispatcher](../extensions/frontend-review-dispatcher/README.md)，在 Tools 選單啟用其 `environment`／`runStage`，並明確設定預期模型。其他 coordinator 啟用 `agent/runSubagent`。
5. 確認 Agent picker 只有本 catalog 的 **Frontend Implementation**、**Frontend Review**、**VS Code Skill Creator** 三個入口（其他個人 Agent 不受影響）。
6. 選取 **Frontend Review** 並要求 staged review；在測試 Repository 暫存小型 diff，確認主 Agent 顯示兩個以上獨立 `Frontend Reviewer` subagent calls。
7. 執行 Repository validator：

```bash
python3 -m pip install -r requirements-dev.txt
python3 scripts/validate_skill_catalog.py
python3 -m unittest -v tests/test_vscode_conversion.py
```

## 工作流入口

| 需求 | Custom Agent |
|---|---|
| 執行已核准計畫 | Frontend Implementation |
| Review `git diff --cached` | Frontend Review（staged mode） |
| Review branch merge-base 到 source 的貢獻 | Frontend Review（branch mode） |
| 解釋 staged intent 並產生多個單行 commit subjects | `/frontend-staged-commit-message` Agent Skill |

各 user-facing Agent 的適用情境、附件建議、最小輸入與完整輸入模板，請參考 [`AGENT_USAGE_GUIDE.zh-TW.md`](./AGENT_USAGE_GUIDE.zh-TW.md)。

Worker agents 設定 `user-invocable: false`，這是 VS Code 官方文件中「不顯示在 picker、但仍可作為 subagent」的標準做法。Worker 不設定 `disable-model-invocation: true`，因為該欄位會禁止一般模型呼叫；各 coordinator 仍以明確的 `agents` allowlist 限制自己可選用的 worker。

## Subagent 方法核對

本 catalog 使用的是 VS Code **Local harness** 的 Coordinator/Worker 方法：

```yaml
tools: [agent, read, search]
agents:
  - Frontend Reviewer
```

Frontend Review 的 main agent 透過 `frontend-skill.frontend-review-dispatcher/runStage` 每階段提交一次計畫，由 Extension 直接呼叫 Local subagent；main agent 不逐個派工。預設一次啟動所有就緒任務，失敗等待 60 秒，每任務最多 5 次嘗試；單次上限預設 15 分鐘，可調整。結果分檔保存到 checkout 外，全階段結束只回傳 manifest 位置，main agent 再分批讀取，包含失敗紀錄。詳見[批次派工協定](../skills/frontend-staged-review-workflow/references/batch-dispatch.md)。

其他 coordinator 仍以 `#tool:agent/runSubagent` 直接呼叫工具。Extension 的後端呼叫和這些直接呼叫都使用 `agentName` 指定 worker、`description` 簡述工作、`prompt` 提供完整任務；review Extension 另明確提供預期 `model`。`agents` 中的名稱區分大小寫，必須與 worker 的 `name` 完全一致。省略 `agentName` 會繼承目前 agent，不能當成嚴格 review 的匿名備援。Local 呼叫為 stateless one-shot；原生 Copilot 的 `task` 不是這個 API 的別名。

三個 coordinator 均設定 `disable-model-invocation: true` 並執行頂層檢查；worker 沒有 `agent` tool，且明確設定 `agents: []`。`chat.subagents.allowInvocationsFromSubagents` 維持 `false`。這些是本 catalog 的單層流程限制，並不表示 VS Code 不支援有界的 recursive workflows。

`context: fork` 是另一種「整個 Skill 在隔離 subagent 執行」的 VS Code 功能，不是本 catalog 多 worker workflow 的編排機制。Coordinator workflows 不使用 `context: fork`，避免在 forked skill 裡形成預設禁止的第二層 subagent。

## 官方規格

- [Agent Skills](https://code.visualstudio.com/docs/agent-customization/agent-skills)
- [Custom agents](https://code.visualstudio.com/docs/agent-customization/custom-agents)
- [Subagents](https://code.visualstudio.com/docs/agents/run/subagents)
- [Custom instructions](https://code.visualstudio.com/docs/agent-customization/custom-instructions)
- [Language models / BYOK](https://code.visualstudio.com/docs/agent-customization/language-models)
