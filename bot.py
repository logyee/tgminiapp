from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Dict, Optional, Tuple

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

from app.reminders import ReminderManager
from app.storage import Storage

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

WEEKDAYS = {
    "monday": 0,
    "mon": 0,
    "tuesday": 1,
    "tue": 1,
    "wednesday": 2,
    "wed": 2,
    "thursday": 3,
    "thu": 3,
    "thurs": 3,
    "friday": 4,
    "fri": 4,
    "saturday": 5,
    "sat": 5,
    "sunday": 6,
    "sun": 6,
}


def validate_time(value: str) -> bool:
    try:
        hour, minute = value.split(":", 1)
        hour_i = int(hour)
        minute_i = int(minute)
        return 0 <= hour_i < 24 and 0 <= minute_i < 60
    except (ValueError, AttributeError):
        return False


def parse_schedule(text: str) -> Tuple[Optional[Dict], Optional[str]]:
    if not text:
        return None, "請提供提醒頻率，例如 `daily 09:00`。"
    parts = text.split()
    if not parts:
        return None, "請提供提醒頻率，例如 `daily 09:00`。"
    kind = parts[0].lower()

    if kind == "once" and len(parts) >= 3:
        date_part = parts[1]
        time_part = parts[2]
        if not validate_time(time_part):
            return None, "時間格式錯誤，請使用 HH:MM。"
        try:
            from datetime import datetime

            datetime.fromisoformat(f"{date_part}T{time_part}")
        except ValueError:
            return None, "日期格式錯誤，請使用 YYYY-MM-DD HH:MM。"
        return {"type": "once", "at": f"{date_part}T{time_part}"}, None

    if kind == "daily" and len(parts) >= 2:
        time_part = parts[1]
        if not validate_time(time_part):
            return None, "時間格式錯誤，請使用 HH:MM。"
        return {"type": "daily", "time": time_part}, None

    if kind == "weekly" and len(parts) >= 3:
        day_part = parts[1].lower()
        time_part = parts[2]
        if day_part not in WEEKDAYS:
            return None, "星期格式錯誤，請使用 Monday 這樣的寫法。"
        if not validate_time(time_part):
            return None, "時間格式錯誤，請使用 HH:MM。"
        return {"type": "weekly", "day": WEEKDAYS[day_part], "time": time_part}, None

    if kind == "weekdays" and len(parts) >= 2:
        time_part = parts[1]
        if not validate_time(time_part):
            return None, "時間格式錯誤，請使用 HH:MM。"
        return {"type": "weekdays", "time": time_part}, None

    if kind == "weekends" and len(parts) >= 2:
        time_part = parts[1]
        if not validate_time(time_part):
            return None, "時間格式錯誤，請使用 HH:MM。"
        return {"type": "weekends", "time": time_part}, None

    if kind == "interval" and len(parts) >= 2:
        try:
            minutes = int(parts[1])
        except ValueError:
            return None, "請提供正確的分鐘數，例如 `interval 30`。"
        if minutes <= 0:
            return None, "分鐘數必須大於 0。"
        frequency = {"type": "interval", "minutes": minutes}
        if len(parts) >= 3:
            time_part = parts[2]
            if not validate_time(time_part):
                return None, "時間格式錯誤，請使用 HH:MM。"
            frequency["start_time"] = time_part
        return frequency, None

    return None, (
        "無法識別的頻率格式，支持 `once`, `daily`, `weekly`, `weekdays`, `weekends`, `interval`。"
    )


def format_frequency(frequency: Dict) -> str:
    kind = frequency.get("type")
    if kind == "once":
        return f"一次性 {frequency.get('at')}"
    if kind == "daily":
        return f"每天 {frequency.get('time')}"
    if kind == "weekly":
        day = frequency.get("day")
        day_name = next((name for name, idx in WEEKDAYS.items() if idx == day and len(name) > 3), day)
        return f"每週 {day_name} {frequency.get('time')}"
    if kind == "weekdays":
        return f"工作日 {frequency.get('time')}"
    if kind == "weekends":
        return f"週末 {frequency.get('time')}"
    if kind == "interval":
        base = f"每 {frequency.get('minutes')} 分鐘"
        start = frequency.get("start_time")
        if start:
            base += f"，起始時間 {start}"
        return base
    return "未知頻率"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "你好！我是你的提醒小助手。\n"
        "使用 `/add 標題 | 頻率` 來新增提醒，例如：\n"
        "`/add 喝水 | daily 09:00`\n"
        "`/add 週報 | weekly Friday 17:30`\n"
        "可用頻率：once、daily、weekly、weekdays、weekends、interval。\n"
        "預設時區為 UTC，可用 `/set_timezone +8` 調整。",
        parse_mode="Markdown",
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await start(update, context)


async def add_reminder(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    manager: ReminderManager = context.application.bot_data["reminder_manager"]
    text = update.message.text or ""
    if "|" not in text:
        await update.message.reply_text("請使用 `/add 標題 | 頻率` 的格式。", parse_mode="Markdown")
        return
    title_part, schedule_part = [part.strip() for part in text.split("|", 1)]
    if title_part.startswith("/add"):
        title = title_part[4:].strip()
    else:
        title = title_part.strip()
    if not title:
        await update.message.reply_text("請提供提醒標題。")
        return
    frequency, error = parse_schedule(schedule_part)
    if error:
        await update.message.reply_text(error)
        return
    reminder = await manager.add_reminder(update.effective_user.id, title, frequency)
    await update.message.reply_text(
        f"已新增提醒：{title}\n頻率：{format_frequency(reminder.frequency)}\nID：{reminder.id}"
    )


async def list_reminders(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    manager: ReminderManager = context.application.bot_data["reminder_manager"]
    reminders = await manager.list_reminders(update.effective_user.id)
    if not reminders:
        await update.message.reply_text("目前沒有提醒。使用 /add 來新增。")
        return
    lines = []
    for item in reminders:
        lines.append(
            f"ID: {item.get('id')}\n標題: {item.get('title')}\n頻率: {format_frequency(item.get('frequency', {}))}\n"
        )
    await update.message.reply_text("\n".join(lines))


async def remove_reminder(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    if not context.args:
        await update.message.reply_text("請提供要刪除的提醒 ID，例如 `/remove <ID>`。", parse_mode="Markdown")
        return
    reminder_id = context.args[0]
    manager: ReminderManager = context.application.bot_data["reminder_manager"]
    removed = await manager.remove_reminder(update.effective_user.id, reminder_id)
    if removed:
        await update.message.reply_text("已刪除提醒。")
    else:
        await update.message.reply_text("找不到對應的提醒 ID。")


async def set_timezone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    if not context.args:
        await update.message.reply_text("請提供時區，例如 `/set_timezone +8`。", parse_mode="Markdown")
        return
    try:
        offset = int(context.args[0])
    except ValueError:
        await update.message.reply_text("時區格式錯誤，請輸入整數，例如 +8 或 -5。")
        return
    manager: ReminderManager = context.application.bot_data["reminder_manager"]
    await manager.set_timezone(update.effective_user.id, offset)
    await update.message.reply_text(f"已更新時區：UTC{offset:+d}")


async def show_timezone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    manager: ReminderManager = context.application.bot_data["reminder_manager"]
    offset = await manager.get_timezone(update.effective_user.id)
    await update.message.reply_text(f"目前設定時區：UTC{offset:+d}")


async def post_init(application: Application) -> None:
    manager: ReminderManager = application.bot_data["reminder_manager"]
    await manager.initialize()


def build_application(token: str) -> Application:
    application = Application.builder().token(token).post_init(post_init).build()
    storage = Storage(Path("data/state.json"))
    manager = ReminderManager(storage, application.job_queue)
    application.bot_data["reminder_manager"] = manager
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("add", add_reminder))
    application.add_handler(CommandHandler("list", list_reminders))
    application.add_handler(CommandHandler("remove", remove_reminder))
    application.add_handler(CommandHandler("set_timezone", set_timezone))
    application.add_handler(CommandHandler("timezone", show_timezone))
    return application


def main() -> None:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("請先在環境變數 BOT_TOKEN 中設定 Telegram Bot Token")
    application = build_application(token)
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
