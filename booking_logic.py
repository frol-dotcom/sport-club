# -*- coding: utf-8 -*-
"""
booking_logic.py — серверная логика онлайн-записи на тренировки.
Проект: веб-приложение «Спортивный клуб» (ветвь feature-booking).
Форма booking_form.html отправляет JSON на /api/booking, здесь она обрабатывается.
"""

import json
from datetime import datetime

# Расписание тренировок клуба «Атлет»
SCHEDULE = {
    "powerlifting": {"name": "Пауэрлифтинг", "days": [0, 2, 4], "time": "18:00", "capacity": 12},
    "boxing":       {"name": "Бокс",         "days": [1, 3],    "time": "19:00", "capacity": 10},
    "yoga":         {"name": "Йога",         "days": [0, 2],    "time": "08:00", "capacity": 15},
    "swimming":     {"name": "Плавание",     "days": [1, 3, 5], "time": "10:00", "capacity": 8},
    "crossfit":     {"name": "Кроссфит",     "days": [5],       "time": "12:00", "capacity": 14},
}

# Хранилище записей (в реальном проекте — таблица bookings из БД, см. schema.docx)
bookings = []


def book(data: dict) -> dict:
    """Создаёт запись на тренировку. Возвращает JSON-ответ для формы."""
    fio = (data.get("fio") or "").strip()
    phone = (data.get("phone") or "").strip()
    training = (data.get("training") or "").strip()
    date_str = (data.get("date") or "").strip()

    # Валидация данных
    if not fio or not phone:
        return {"status": "error", "message": "Заполните ФИО и телефон."}
    if training not in SCHEDULE:
        return {"status": "error", "message": "Такой тренировки нет в расписании."}
    try:
        training_date = datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        return {"status": "error", "message": "Некорректная дата занятия."}
    if training_date.weekday() not in SCHEDULE[training]["days"]:
        return {"status": "error",
                "message": f"Тренировка «{SCHEDULE[training]['name']}» не проводится в этот день."}
    if len([b for b in bookings if b["training"] == training
            and b["date"] == date_str]) >= SCHEDULE[training]["capacity"]:
        return {"status": "error", "message": "Группа на это занятие уже заполнена."}

    booking = {
        "id": len(bookings) + 1,
        "fio": fio,
        "phone": phone,
        "training": training,
        "date": date_str,
        "created": datetime.now().isoformat(timespec="seconds"),
    }
    bookings.append(booking)
    return {"status": "ok",
            "message": f"Запись №{booking['id']} на «{SCHEDULE[training]['name']}» {date_str} принята."}


def cancel(booking_id: int) -> dict:
    """Отменяет запись по её номеру."""
    for b in bookings:
        if b["id"] == booking_id:
            bookings.remove(b)
            return {"status": "ok", "message": f"Запись №{booking_id} отменена."}
    return {"status": "error", "message": f"Запись №{booking_id} не найдена."}


# Тестовый запуск: python booking_logic.py
if __name__ == "__main__":
    # Корректная заявка (пауэрлифтинг проходит по понедельникам, 0 = пн)
    request = {"fio": "Иванов Иван Иванович", "phone": "+79001234567",
               "training": "powerlifting", "date": "2026-12-21"}
    print("Заявка:", json.dumps(book(request), ensure_ascii=False))

    # Ошибка: кроссфит не проводится в понедельник
    bad = {"fio": "Петров Пётр", "phone": "+79007654321",
           "training": "crossfit", "date": "2026-12-21"}
    print("Ошибка:", json.dumps(book(bad), ensure_ascii=False))
