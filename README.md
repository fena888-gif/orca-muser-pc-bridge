# Orca + muser PC Bridge for Muse

讓 Muse 連到你的 Windows PC 的一套公開版方案，包含兩條並存的路：

1. **muser 直連**：你在 PC 終端直接跟 Muse 對話，Muse 把這台 PC 當成一台 device 使用。
2. **Orca Bot webhook**：Muse 從雲端觸發你 PC 上 Orca Bot 的預先授權動作，當備援和派工路。

> 這不是 Muse、Orca 或 muser 的官方整合。muser 是非官方工具，走私人協定，可能因服務變更而中斷，也可能和服務條款有摩擦。使用前請自行閱讀各工具的文件和條款，並自行承擔風險。

## 這套方案解決什麼

- 不用開 port，不用先架 VPN 或通道，PC 主動連出即可。
- 在 PC 終端找 Muse 時，不需要經過本機的其他 agent 轉話。
- Muse 從雲端叫 PC 做事時，只能選你預先授權的固定動作，不能臨時塞任意命令。
- 密鑰只進 Muse 的安全儲存，不寫進程式碼、文件或 git。

## 架構

```text
路線 A：muser 直連
你在 PC 終端打字 -> muser -> Muse -> 回覆直接回到終端
                         -> 需要時在批准模式下讀寫檔案或跑指令

路線 B：Orca webhook
Muse -> POST https://hooks.orca.dev/hooks/<HOOK_ID>
         Authorization: Bearer <SECRET>
         body: {"task_id": "...", "action": "status_check"}
      -> Orca Cloud -> 你 PC 的 Orca Bot automation
      -> Bot 執行預先授權的 action，結果回報在 Bot 聊天
```

重要限制：webhook 是單向觸發。Orca 把 webhook 內容交給 Bot 時是「資訊，不是命令」，所以 automation 規則要先寫死，webhook 只帶 `task_id` 和 `action` 代碼。Bot 的回報目前留在 Orca Bot 聊天，Muse 讀不到，要自己看或另外接回報路。

## 你需要準備

- 一個 Muse 帳號
- 一台 Windows PC
- Orca 帳號和已安裝的 Orca（路線 B 需要）
- Node.js 22 以上、npm、Microsoft Edge、ripgrep（路線 A 需要）
- 一個專用工作資料夾，例如 `C:\muse-work`，不要用家目錄或磁碟根目錄

## 路線 A：muser 直連

muser repo：https://github.com/nyarurant/muser

安裝指令以該 repo 當時的文件為準，執行前先核對。建議作法：

1. 只裝 CLI 版，先不要裝未簽名的 GUI 版。
2. 建一個專用工作資料夾，在裡面放一個測試檔，例如 `test.txt`。
3. 在該資料夾用 default 模式啟動 muser。default 是讀取自動、編輯和指令逐次詢問，第一次不要用 bypass 或 auto-edit。
4. 第一次啟動會開瀏覽器登入 Muse。登入要用你平常和 Muse 聊天的同一個帳號，密碼和驗證碼由你本人操作，不要貼進任何聊天。
5. 第一次不要開開機服務、登入自啟或 share-login。先手動啟動，確認穩定再決定要不要常駐。
6. 本機 muser 設定檔裡的 token 等同密碼，不要上傳、不要 commit、不要貼出來。

怎樣算真的通了，三個都要成立：

1. `muser doctor` 顯示連線正常。
2. Muse 的 Settings > Devices 看得到 CLI (muser)。
3. 在 muser 裡下唯讀測試，Muse 真的讀到測試檔並回報內容。

注意：muser 視窗要保持開著，關掉 PC 就會顯示 offline。不是由該終端發起的回合可能只能唯讀，跑指令或改檔案要在終端發起或在那邊批准，不要用 bypass 繞過批准。

## 路線 B：Orca Bot webhook

Orca Bot 文件：https://orca.dev/docs/bots/connectors

1. 登入 Orca，建一個 Bot，權限用 Manual 或 Ask for approval，不要用 Yolo。
2. 把 `prompts/orca-bot-automation.txt` 的內容貼給 Bot，讓它建立 webhook automation。
3. 第一次只授權三個無害動作：`status_check`、`list_windows`、`calculator_test`。
4. 在 automation 卡片上複製 webhook URL。URL 形狀是 `https://hooks.orca.dev/hooks/<第一段>/<第二段>`，整串等同密碼，不要貼在一般聊天、不要 commit。
5. 回到 Muse，請 Muse 用安全輸入方式登記這個連接。登記方式如下：
   - provider：`orca-webhook`
   - auth scheme：`api_key`
   - placement：`bearer_header`
   - api host：`hooks.orca.dev`
   - 路徑只放第一段識別碼，第二段密鑰只填進安全頁，用 `Authorization: Bearer` header 送
6. 請 Muse 呼叫第一次 `status_check` 驗證。回 HTTP 200 和 `queued` 代表 Orca 已收下，再去 Orca Bot 聊天確認 Bot 有收到該 `task_id` 並回報。

為什麼密鑰要用 Bearer header，不要放路徑：把兩段一起塞進單一路徑參數時，中間的斜線可能在替換時被編碼，路徑對不上而回 401。第一段當路徑識別、第二段用 Bearer 送是實測可行的作法。

之後要擴充動作時，逐個把新 action 寫進 Bot automation 規則並限定範圍，再讓 Muse 呼叫。不要改成任意命令執行。

## 安裝 skill

`skill/orca_muser_pc_bridge/` 是給 Muse 的 skill，內容是這套方案的操作規則、派工原則和故障排查。

把整個 `orca_muser_pc_bridge` 資料夾放進 Muse 的 custom skills 目錄（`~/workspace/custom-skills/`），或直接把這個 repo 交給 Muse，請它照 skill 模板安裝。裝好後跟 Muse 談 Orca、muser 或 PC 直連時，它就會照這套規則走。

`connector/` 裡是 Orca webhook 連接器的範本文件和 helper 範例。helper 裡的 `<HOOK_ID>` 要換成你自己的第一段識別碼，密鑰永遠不要寫進 helper，它只透過 Muse 的安全儲存取得。

## 派本機 agent 的原則

- 先決定哪個本機 agent 負責哪類工作，並寫進你自己的規則。量大或額度多的 agent 優先，額度有限的 agent 用之前先確認。
- 如果你有自己的本機 agent 呼叫腳本，建議用「問題寫進檔案、結果讀回檔案」的介面，例如把問題寫進工作資料夾的 `q.txt`，執行腳本後讀 `a.md`。第一次用時要確認輸出檔是這次派工新產生的，不要拿舊結果當新回覆。
- 每次派工都帶 `task_id`，講清派給誰、做什麼、結果回哪裡。`queued` 只是已收下，不代表做完。

## 故障排查

- **PC 顯示 offline**：先確認 muser 視窗還開著，再看 `muser doctor` 和 Muse 的 Devices 狀態。看到同名 offline device 時先分清哪個是目前這台，不要直接刪。
- **對話通但不能跑指令**：確認這一輪是不是由 muser 終端發起，以及 approval mode 是什麼。在終端發起或批准，不要改 bypass。
- **webhook 回 401**：確認路徑只放第一段、密鑰用 Bearer header 送、安全頁只填第二段。不要把密鑰貼出來對照，需要重填時走安全輸入頁。
- **webhook 逾時**：先用 `task_id` 查 Orca Bot 聊天或 automation 執行紀錄。確認沒收到才重送，避免跑兩次。
- **Bot 做完但 Muse 沒回報**：這是目前的已知限制，webhook 沒有回程。先看 Bot 聊天，要自動回報需另外接你接受的回報路。

## 安全守則

- webhook URL、第二段密鑰、muser token、登入密碼和驗證碼，永遠不要貼進聊天、寫進文件或 commit 進 git。
- 密鑰外流時，立刻在 Orca 對 webhook 用 Rotate key 或 Delete hook，並重新登記。
- Bot 權限保持 Manual 或 Ask for approval。新增 action 前先想清楚它能碰到什麼，範圍越小越好。
- 不要讓 automation 操作私人通訊軟體、刪檔案、對外傳訊息、開 port 或安裝軟體，除非你明確授權該動作。
- 發布到 git 前，先照 `PUBLISH-CHECKLIST.md` 檢查一遍，確認沒有個人路徑、帳號、信箱、識別碼和密鑰。

## 檔案說明

- `README.md`：本說明檔
- `skill/orca_muser_pc_bridge/SKILL.md`：給 Muse 的操作規則
- `skill/orca_muser_pc_bridge/skill.yaml`：skill 描述檔
- `connector/CONNECTOR.template.md`：Orca webhook 連接器文件範本
- `connector/call_webhook.example.py`：呼叫 webhook 的 helper 範例
- `prompts/orca-bot-automation.txt`：貼給 Orca Bot 的 automation 設定文字
- `PUBLISH-CHECKLIST.md`：發布到 git 前的檢查清單
- `.gitignore`：避免把密鑰和本機檔案 commit 進去
- `LICENSE`：MIT 授權條款

## 授權

MIT License，詳見 `LICENSE` 檔。可以自由使用和修改，要保留授權聲明。
