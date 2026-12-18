"""booking.py — простейший скрипт записи на тренировку
веб-приложения «Спортивный клуб»."""

from datetime import datetime

TRAININGS = {
    "Йога": {"hall": 2, "coach": "Иванова М. С.", "time": "07:00", "seats": 15},
    "Кроссфит": {"hall": 1, "coach": "Петров А. В.", "time": "09:00", "seats": 12},
    "Бокс": {"hall": "ринг", "coach": "Сидоров К. Н.", "time": "18:00", "seats": 10},
}

bookings = []


def book(client_name, training_name):
    """Записать клиента на тренировку, если есть свободные места."""
    training = TRAININGS.get(training_name)
    if training is None:
        print(f"Тренировка «{training_name}» не найдена.")
        return None
    if training["seats"] <= 0:
        print(f"На «{training_name}» нет свободных мест.")
        return None
    training["seats"] -= 1
    record = {
        "client": client_name,
        "training": training_name,
        "time": training["time"],
        "booked_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
    }
    bookings.append(record)
    print(f"{client_name}, вы записаны на «{training_name}» ({training['time']}, "
          f"зал {training['hall']}). Тренер: {training['coach']}.")
    return record


def cancel(client_name, training_name):
    """Отменить запись клиента на тренировку."""
    for i, rec in enumerate(bookings):
        if rec["client"] == client_name and rec["training"] == training_name:
            bookings.pop(i)
            TRAININGS[training_name]["seats"] += 1
            print(f"Запись {client_name} на «{training_name}» отменена.")
            return True
    print("Запись не найдена.")
    return False


if __name__ == "__main__":
    book("Иван Петров", "Кроссфит")
    book("Мария Смирнова", "Йога")
    book("Пётр Иванов", "Бокс")
    cancel("Мария Смирнова", "Йога")
    print("Текущие записи:", bookings)
