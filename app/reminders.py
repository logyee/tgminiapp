from __future__ import annotations

import asyncio
import datetime as dt
import uuid
from dataclasses import dataclass
from typing import Any, Dict, List, Literal, Optional

from telegram.ext import CallbackContext

from .storage import Storage

FrequencyType = Literal["once", "daily", "weekly", "interval", "weekdays", "weekends"]


@dataclass
class Reminder:
    id: str
    title: str
    frequency: Dict[str, Any]
    created_at: str

    def as_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "frequency": self.frequency,
            "created_at": self.created_at,
        }


class ReminderManager:
    def __init__(self, storage: Storage, job_queue) -> None:
        self._storage = storage
        self._job_queue = job_queue
        self._lock = asyncio.Lock()
        self._data = self._storage.load()

    async def initialize(self) -> None:
        async with self._lock:
            for user_id, user_data in self._data.get("users", {}).items():
                tz_offset = user_data.get("timezone_offset", 0)
                for reminder in user_data.get("reminders", []):
                    self._schedule_job(int(user_id), reminder, tz_offset)

    async def add_reminder(
        self,
        user_id: int,
        title: str,
        frequency: Dict[str, Any],
    ) -> Reminder:
        reminder = Reminder(
            id=str(uuid.uuid4()),
            title=title,
            frequency=frequency,
            created_at=dt.datetime.utcnow().isoformat() + "Z",
        )
        async with self._lock:
            user = self._get_user_data(user_id)
            user["reminders"].append(reminder.as_dict())
            self._storage.save(self._data)
            tz_offset = user.get("timezone_offset", 0)
            self._schedule_job(user_id, reminder.as_dict(), tz_offset)
        return reminder

    async def remove_reminder(self, user_id: int, reminder_id: str) -> bool:
        async with self._lock:
            user = self._get_user_data(user_id)
            reminders = user.get("reminders", [])
            new_reminders = [r for r in reminders if r.get("id") != reminder_id]
            if len(new_reminders) == len(reminders):
                return False
            user["reminders"] = new_reminders
            self._storage.save(self._data)
            self._remove_job(user_id, reminder_id)
            return True

    async def list_reminders(self, user_id: int) -> List[Dict[str, Any]]:
        async with self._lock:
            user = self._get_user_data(user_id)
            return list(user.get("reminders", []))

    async def set_timezone(self, user_id: int, offset_hours: int) -> None:
        async with self._lock:
            user = self._get_user_data(user_id)
            user["timezone_offset"] = offset_hours
            self._storage.save(self._data)
            for reminder in user.get("reminders", []):
                self._schedule_job(user_id, reminder, offset_hours)

    async def get_timezone(self, user_id: int) -> int:
        async with self._lock:
            user = self._get_user_data(user_id)
            return int(user.get("timezone_offset", 0))

    async def handle_once_completion(self, user_id: int, reminder_id: str) -> None:
        async with self._lock:
            user = self._get_user_data(user_id)
            reminders = user.get("reminders", [])
            new_reminders = [r for r in reminders if r.get("id") != reminder_id]
            if len(new_reminders) != len(reminders):
                user["reminders"] = new_reminders
                self._storage.save(self._data)

    def _get_user_data(self, user_id: int) -> Dict[str, Any]:
        users = self._data.setdefault("users", {})
        return users.setdefault(str(user_id), {"timezone_offset": 0, "reminders": []})

    def _schedule_job(self, user_id: int, reminder: Dict[str, Any], tz_offset: int) -> None:
        job_name = self._job_name(user_id, reminder["id"])
        self._remove_job(user_id, reminder["id"])
        frequency = reminder.get("frequency", {})
        freq_type: FrequencyType = frequency.get("type", "daily")
        timezone = dt.timezone(dt.timedelta(hours=tz_offset))

        if freq_type == "once":
            run_at = self._parse_once_datetime(frequency, timezone)
            if run_at is None:
                return
            if run_at <= dt.datetime.now(timezone):
                return
            self._job_queue.run_once(
                reminder_callback,
                when=run_at,
                name=job_name,
                data={"user_id": user_id, "reminder": reminder},
            )
        elif freq_type == "daily":
            time_obj = self._parse_time(frequency.get("time"))
            if time_obj is None:
                return
            self._job_queue.run_daily(
                reminder_callback,
                time=time_obj,
                name=job_name,
                days=tuple(range(7)),
                data={"user_id": user_id, "reminder": reminder},
                timezone=timezone,
            )
        elif freq_type == "weekly":
            time_obj = self._parse_time(frequency.get("time"))
            day = frequency.get("day")
            if time_obj is None or day is None:
                return
            days = (int(day),)
            self._job_queue.run_daily(
                reminder_callback,
                time=time_obj,
                days=days,
                name=job_name,
                data={"user_id": user_id, "reminder": reminder},
                timezone=timezone,
            )
        elif freq_type == "weekdays":
            time_obj = self._parse_time(frequency.get("time"))
            if time_obj is None:
                return
            self._job_queue.run_daily(
                reminder_callback,
                time=time_obj,
                days=(0, 1, 2, 3, 4),
                name=job_name,
                data={"user_id": user_id, "reminder": reminder},
                timezone=timezone,
            )
        elif freq_type == "weekends":
            time_obj = self._parse_time(frequency.get("time"))
            if time_obj is None:
                return
            self._job_queue.run_daily(
                reminder_callback,
                time=time_obj,
                days=(5, 6),
                name=job_name,
                data={"user_id": user_id, "reminder": reminder},
                timezone=timezone,
            )
        elif freq_type == "interval":
            minutes = frequency.get("minutes")
            if not isinstance(minutes, int) or minutes <= 0:
                return
            start_time = frequency.get("start_time")
            first = None
            if isinstance(start_time, str):
                parsed = self._parse_time(start_time)
                if parsed is not None:
                    now = dt.datetime.now(timezone)
                    candidate = dt.datetime.combine(now.date(), parsed, tzinfo=timezone)
                    if candidate < now:
                        candidate += dt.timedelta(days=1)
                    first = candidate
            self._job_queue.run_repeating(
                reminder_callback,
                interval=dt.timedelta(minutes=minutes),
                first=first,
                name=job_name,
                data={"user_id": user_id, "reminder": reminder},
            )

    def _remove_job(self, user_id: int, reminder_id: str) -> None:
        job_name = self._job_name(user_id, reminder_id)
        current_jobs = self._job_queue.get_jobs_by_name(job_name)
        if not current_jobs:
            return
        for job in current_jobs:
            job.schedule_removal()

    @staticmethod
    def _job_name(user_id: int, reminder_id: str) -> str:
        return f"reminder:{user_id}:{reminder_id}"

    @staticmethod
    def _parse_time(value: Optional[str]) -> Optional[dt.time]:
        if not isinstance(value, str):
            return None
        try:
            hour, minute = [int(part) for part in value.split(":", 1)]
            return dt.time(hour=hour, minute=minute)
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _parse_once_datetime(frequency: Dict[str, Any], timezone: dt.tzinfo) -> Optional[dt.datetime]:
        run_at = frequency.get("at")
        if not isinstance(run_at, str):
            return None
        try:
            moment = dt.datetime.fromisoformat(run_at)
        except ValueError:
            return None
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=timezone)
        else:
            moment = moment.astimezone(timezone)
        return moment


def reminder_callback(context: CallbackContext) -> None:
    job_data = context.job.data or {}
    user_id = job_data.get("user_id")
    reminder = job_data.get("reminder", {})
    title = reminder.get("title", "提醒")
    reminder_id = reminder.get("id")
    frequency = reminder.get("frequency", {})
    message = frequency.get("message_override", title)
    if user_id is None:
        return
    context.application.create_task(
        context.bot.send_message(chat_id=user_id, text=f"🔔 {message}")
    )
    if frequency.get("type") == "once" and reminder_id is not None:
        manager: ReminderManager = context.application.bot_data.get("reminder_manager")
        if manager is not None:
            context.application.create_task(manager.handle_once_completion(user_id, reminder_id))
