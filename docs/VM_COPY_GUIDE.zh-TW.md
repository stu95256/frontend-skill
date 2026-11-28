# Ubuntu VM：VS Code Chat Catalog 快速移植

本指南的目標是把整套 frontend catalog 一次放進 Ubuntu VM，讓 VS Code Chat 在所有專案中共用。

本套件的 coordinator 設定適用 **VS Code Local＋BYOK**。請在新 Chat session 選 Local；原生 Copilot 的 `task` 與 agent schema 需要另外適配，不能只靠 BYOK 開關或檔案複製完成移植。

安裝完成後，Custom Agent 的中文使用方式與建議輸入格式請參考 [`AGENT_USAGE_GUIDE.zh-TW.md`](./AGENT_USAGE_GUIDE.zh-TW.md)。

## 最終位置

只複製這三類 runtime 資產：

```text
~/.copilot/
├── skills/
│   └── <skill-name>/SKILL.md
├── agents/
│   └── *.agent.md
└── instructions/
    └── *.instructions.md
```

不要把以下 VS Code Profile 檔案搬進 `~/.copilot`：

```text
~/.config/Code/User/chatLanguageModels.json
~/.config/Code/User/settings.json
~/.config/Code/User/prompts/*.prompt.md
```

BYOK API key、token 和其他 credentials 不包含在 bundle 中，也不應加入 Repository 或壓縮檔。

## 方法 A：VM 能連 GitHub（最簡單）

在 Ubuntu VM Terminal 貼上：

```bash
sudo apt-get update
sudo apt-get install -y git python3 python3-pip
git clone https://github.com/stu95256/frontend-skill.git
cd frontend-skill
bash scripts/install-vscode-chat.sh --dry-run
bash scripts/install-vscode-chat.sh
```

以上預設安裝 28 個 core Skills。若 VM 確實需要完整 specialist catalog，改用 `bash scripts/install-vscode-chat.sh --skills all`。

若已經 clone 過：

```bash
cd frontend-skill
git pull --ff-only
bash scripts/install-vscode-chat.sh
```

安裝器會同步所選 profile，並保留 `~/.copilot` 中其他名稱的個人自訂內容。

## 方法 B：複製單一壓縮檔到 VM

### 1. 在來源電腦建立 bundle

從 Repository root 執行：

```bash
bash scripts/build-vscode-chat-bundle.sh
```

產物：

```text
dist/frontend-skill-vscode-chat-bundle.tar.gz
```

### 2. 傳到 VM

可使用 VM shared folder、拖放、USB，或從來源電腦執行：

```bash
scp dist/frontend-skill-vscode-chat-bundle.tar.gz <vm-user>@<vm-ip>:~/
```

### 3. 在 Ubuntu VM 安裝

```bash
cd ~
tar -xzf frontend-skill-vscode-chat-bundle.tar.gz
cd frontend-skill-vscode-chat
bash scripts/install-vscode-chat.sh --dry-run
bash scripts/install-vscode-chat.sh
```

壓縮檔內的安裝器同樣預設 core profile；完整安裝使用 `--skills all`。

這些命令完成檔案安裝；新 Profile 仍須設定 BYOK 模型、確認 Local 的發現位置並完成下面的載入檢查。

## 方法 C：直接複製三個資料夾

如果不使用安裝器，以下做法會安裝完整 catalog，而不是預設 core profile。將 Repository 中的 `skills`、`agents`、`instructions` 複製到 VM 後執行：

```bash
mkdir -p ~/.copilot/skills ~/.copilot/agents ~/.copilot/instructions
cp -a /path/to/copied-catalog/skills/. ~/.copilot/skills/
cp -a /path/to/copied-catalog/agents/. ~/.copilot/agents/
cp -a /path/to/copied-catalog/instructions/. ~/.copilot/instructions/
```

不要只複製 `SKILL.md`；每個 Skill 旁邊的 `references/`、`scripts/`、`templates/`、assets 與 license 都必須保留。

## BYOK 與 VS Code Profile

如果 VM 是全新 VS Code Profile，BYOK 設定要在 VM 的 VS Code 中另外建立。設定位置是：

```text
~/.config/Code/User/chatLanguageModels.json
~/.config/Code/User/settings.json
```

若從另一台 Ubuntu 搬 Profile，關閉 VS Code 後可複製上述檔案，但必須自行安全地重新設定 credentials。不要從 Repository bundle 還原 secrets。

在 `settings.json` 確認：

```json
{
  "chat.subagents.allowInvocationsFromSubagents": false
}
```

用 **Chat: Manage Language Models** 新增模型並在 Local session 選取。模型必須支援 tool calling；review 另需安裝 [Frontend Review Dispatcher](../extensions/frontend-review-dispatcher/README.md)。檢查 worker 的模型由其 agent 檔案指定，需確認 VM 上可用；驗證模型沿用 Extension 設定或 stage plan 的明確選擇。先在來源機器執行 Extension 的 `npm run package`，可讓 bundle 帶入 VSIX；VM 端以 `bash scripts/install-vscode-chat.sh --install-review-extension` 安裝，或在來源未附 VSIX 時於 VM 依 Extension 說明建置。其他 coordinator 使用 `agent/runSubagent`；named workers 均需可發現。`chat.agentHost.byokModels.enabled` 只用於原生 Copilot Agent Host 的實驗性 BYOK 支援，不是 Local 安裝條件。

Local 的個人 agents／instructions 也可能位於 VS Code Profile storage。複製到 `~/.copilot` 後，必須用 Diagnostics 核對實際來源；未載入時依[安裝與發現位置說明](./VS_CODE_CHAT_SETUP.zh-TW.md)設定 `chat.agentFilesLocations`／`chat.instructionsFilesLocations` 或從 Local 的 Customizations UI 建立。不要重複安裝同名角色。

## 安裝後檢查

1. 完全關閉並重新開啟 VS Code，或執行 **Developer: Reload Window**。
2. 建立 Local session，選 BYOK 模型，再執行 **Chat: Open Customizations**。
3. 確認看到 Skills、Agents、Instructions。
4. Review 使用 Extension 的 `environment`／`runStage` 工具；其他 coordinator 確認 `agent/runSubagent` 已啟用。Remote SSH 模式需將 Extension 安裝至擁有 workspace 的遠端 host。
5. 開啟 Chat **Diagnostics**，確認沒有 invalid frontmatter、missing resource 或 duplicate name。
6. 先依 [Extension 的實際派工驗證流程](../extensions/frontend-review-dispatcher/README.md#live-smoke-check) 執行兩個測試 worker，確認具名角色、模型與 manifest／原始結果；再在測試 Repository 暫存小型 diff，選擇 **Frontend Review** 的 staged mode，確認完整流程。單元測試通過不等於已驗證 VM 的 Local／BYOK 派工。

檔案數量快速檢查：

```bash
find ~/.copilot/skills -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l
find ~/.copilot/agents -maxdepth 1 -name '*.agent.md' | wc -l
find ~/.copilot/instructions -maxdepth 1 -name '*.instructions.md' | wc -l
```

本 bundle 應至少安裝：

```text
60 skills
10 custom agents
2 instruction files
```

「至少」是因為 `~/.copilot` 可能已包含其他個人 customization。

## 可選：在 VM 驗證 bundle 本身

在解壓後的 `frontend-skill-vscode-chat` 目錄執行：

```bash
python3 -m pip install -r requirements-dev.txt
python3 scripts/validate_skill_catalog.py
python3 -m unittest -v tests/test_vscode_conversion.py
```

預期 catalog validator 顯示：

```text
VS Code Chat catalog validation passed: 60 skills, 10 custom agents, 2 instruction files, no legacy runtime artifacts
```

## 更新與移除

更新時重新執行安裝器即可覆蓋同名 catalog 檔案：

```bash
bash scripts/install-vscode-chat.sh
```

使用 review 時，也要安裝更新 bundle 所附的 VSIX：

```bash
bash scripts/install-vscode-chat.sh --install-review-extension
```

本次 dispatcher 修正版本為 0.1.2；只複製 skills／agents 不會更新 Extension。此版本會核對具名 worker、結果種類、預期身分、prompt 與明確模型選擇，避免補正階段誤用另一個 worker 的舊結果。舊紀錄仍保留並計入原本的五次上限；缺少完整工作身分的舊結果不會直接重用。更新後重新載入視窗，並重跑上述實際派工驗證。

這是 merge install，只清理安裝器明列的退役項目，其他舊檔不會自動移除。若曾安裝更早的版本，先備份 `~/.copilot`，再手動刪除已確認淘汰的 customization；不要清空整個目錄，以免刪除其他個人資產。
