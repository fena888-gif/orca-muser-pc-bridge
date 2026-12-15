# 發布到 git 前檢查清單

發布前逐項確認，全部打勾再 push。

## 去個人化

- [ ] 沒有你的姓名、暱稱、暗號或個人稱呼
- [ ] 沒有你的信箱、帳號、裝置名稱或 repo 私人資訊
- [ ] 沒有你的本機絕對路徑，例如個人資料夾、交接資料夾或腳本路徑
- [ ] 沒有你個人的 agent 分工偏好，或已改寫成「照使用者定的分工」這類通用說法
- [ ] 範例路徑都是通用範例，例如 `C:\muse-work`

## 密鑰安全

- [ ] 沒有 webhook 完整 URL
- [ ] 沒有 webhook 第一段識別碼的真實值，範本裡只有 `<HOOK_ID>`
- [ ] 沒有第二段密鑰、token、密碼、驗證碼或 cookie
- [ ] helper 裡沒有寫死任何密鑰，只透過 Muse 安全儲存取得
- [ ] `.gitignore` 已排除 `.env`、本機設定和輸出檔

## 內容正確

- [ ] README 的安裝步驟照著做能走完，連結能開
- [ ] 標明 muser 是非官方工具和相關風險
- [ ] 標明 webhook 是單向觸發、回報留在 Bot 聊天
- [ ] 沒有宣稱未實測的入口已通
- [ ] 已選授權條款並加上 LICENSE，或決定不加並知道後果

## 快速掃描

在 repo 資料夾執行下面指令，人工看每一筆命中是不是個人資料或密鑰。把關鍵字換成你自己的名字、帳號和路徑片段再掃一次。

```powershell
Select-String -Path (Get-ChildItem -Recurse -File).FullName -Pattern "orcawh_|hooks\.orca\.dev/hooks/[A-Za-z0-9]|@gmail\.com|@muse\.ai|C:\\Users\\|D:\\" 
```

注意：README 裡 `hooks.orca.dev/hooks/<HOOK_ID>` 這種範本寫法是正常的，真實識別碼和密鑰出現才要刪。
