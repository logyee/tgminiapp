# Telegram 提醒小程式 Bot

這個專案是一個以 Python 撰寫的 Telegram Bot，可協助你設定多種頻率的提醒事項，例如每日、每週、工作日或固定間隔提醒。提醒設定會保存在本地 JSON 檔案中，重啟後仍會自動載入並重新啟動排程。

## 功能特色

- `/add 標題 | 頻率` 新增提醒，支援以下頻率格式：
  - `once YYYY-MM-DD HH:MM`：建立一次性的提醒。
  - `daily HH:MM`：每天固定時間提醒。
  - `weekly <weekday> HH:MM`：每週的指定星期與時間提醒，例如 `weekly Friday 17:30`。
  - `weekdays HH:MM`：每週一到週五提醒。
  - `weekends HH:MM`：每週六日提醒。
  - `interval <minutes> [HH:MM]`：每隔指定分鐘提醒，可選擇加入起始時間。
- `/list` 查詢目前的提醒清單。
- `/remove <提醒ID>` 刪除提醒。
- `/set_timezone <offset>` 設定時區（小時為單位），例如 `+8` 或 `-5`。
- `/timezone` 查看目前設定的時區。

## 快速開始

1. 安裝依賴：
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. 設定環境變數 `BOT_TOKEN` 為你在 @BotFather 取得的 Bot Token。
3. 執行 Bot：
   ```bash
   python bot.py
   ```

Bot 會在 `data/state.json` 中保存使用者的提醒及時區設定，你可以將該資料夾加入備份或配合持久化儲存使用。

## 頻率指令範例

```
/add 喝水 | daily 09:30
/add 寫週報 | weekly Friday 17:00
/add 提交報告 | once 2024-08-10 10:00
/add 起身活動 | interval 60 09:00
```

## 注意事項

- 時區設定以整點小時為單位，若未設定則預設為 UTC。
- `once` 類型的提醒在發送後會自動移除。
- 若需要部署在伺服器上，可搭配 `systemd` 或 Docker 等方式長時間執行。
