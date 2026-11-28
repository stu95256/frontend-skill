# 使用 Base64 將 7z 從 Windows 11 傳送到 Linux

這個流程適合只能傳送或貼上純文字、無法直接傳送二進位檔案的環境。Windows 11 先把 `frontend-skill.7z` 編碼為 `transfer.txt`，並把原始壓縮檔的 SHA-256 儲存到 `frontend-skill.7z.sha256.txt`；Linux 收到兩個文字檔後，再還原壓縮檔並驗證內容是否完全一致。

## 1. Windows 11：打包、轉成 Base64 並儲存 SHA-256

在 Repository root 執行打包腳本，會自動打包 `skills/`、`agents/`、`instructions/`、`extensions/frontend-review-dispatcher/`（含 `frontend-review-dispatcher.vsix`，排除 `node_modules/` 與 `dist/`）、`scripts/`、`tests/`、`docs/` 等檔案為 `base64-transfer/frontend-skill.7z`，並產生 `transfer.txt` 與 `frontend-skill.7z.sha256.txt`：

```powershell
powershell -ExecutionPolicy Bypass -File .\base64-transfer\build-transfer.ps1
```

若已有手動準備好的 `frontend-skill.7z`，也可在 `base64-transfer/` 目錄單獨執行 Base64 編碼與雜湊產生：

```powershell
$archive="frontend-skill.7z"; [Convert]::ToBase64String([IO.File]::ReadAllBytes($archive),[Base64FormattingOptions]::InsertLineBreaks) | Set-Content -Encoding ascii transfer.txt; (Get-FileHash $archive -Algorithm SHA256).Hash.ToLowerInvariant() | Set-Content -Encoding ascii frontend-skill.7z.sha256.txt
```

指令會產生兩個要傳送到 Linux 的純文字檔：

```text
transfer.txt
frontend-skill.7z.sha256.txt
```

- `transfer.txt`：`frontend-skill.7z` 的 Base64 內容。
- `frontend-skill.7z.sha256.txt`：原始 `frontend-skill.7z` 的 SHA-256。

## 2. 將文字檔傳送到 Linux

把以下兩個檔案放進 Linux 的同一個目錄：

```text
transfer.txt
frontend-skill.7z.sha256.txt
```

## 3. Linux：還原 7z 並驗證 SHA-256

在該目錄執行以下一行指令：

```bash
base64 --ignore-garbage --decode transfer.txt > frontend-skill.7z && printf '%s  %s\n' "$(tr -d '\r\n' < frontend-skill.7z.sha256.txt)" frontend-skill.7z | sha256sum --check -
```

`--ignore-garbage` 會忽略 Windows 產生的 CRLF 換行字元。驗證成功時會顯示：

```text
frontend-skill.7z: OK
```

如果顯示 `FAILED` 或指令回傳非零狀態，代表 Base64 文字、SHA-256 檔案或還原後的壓縮檔不一致；不要解壓或使用該檔案，應重新傳送。

驗證成功後即可解壓縮：

```bash
7z x frontend-skill.7z
```

解壓後進入專案目錄執行：

```bash
cd frontend-skill
bash scripts/install-vscode-chat.sh --dry-run
bash scripts/install-vscode-chat.sh --install-review-extension
```

（若壓縮檔為舊版快照且不含 VSIX，請先省略 `--install-review-extension` 或於 VM 依 `extensions/frontend-review-dispatcher/README.md` 建置。）

每次更新專案內容或 `extensions/frontend-review-dispatcher/frontend-review-dispatcher.vsix` 後，都必須重新執行 `powershell -ExecutionPolicy Bypass -File .\base64-transfer\build-transfer.ps1` 產生 `transfer.txt` 與 `frontend-skill.7z.sha256.txt`，並確認 Base64 還原後的 SHA-256 與原始壓縮檔相同。SHA-256 只證明傳輸完整，不證明內容已完成目標環境的 VS Code session 驗證。

## 流程摘要

```text
Windows 11
frontend-skill.7z
        ├─ Base64 ──> transfer.txt
        └─ SHA-256 ─> frontend-skill.7z.sha256.txt
                         │
                         ▼
                 傳送兩個純文字檔
                         │
                         ▼
Linux
transfer.txt ── Base64 decode ──> frontend-skill.7z
                                      │
frontend-skill.7z.sha256.txt ─────────┴─> sha256sum 驗證
```
