# -*- coding: utf-8 -*-
"""
test_booking.py — автотесты серверной логики записи (booking_logic.py).
Проект: веб-приложение «Спортивный клуб» (ветвь feature-testing).

Тестируются функции book() и cancel() из booking_logic.py.
Тесты соответствуют тест-кейсам из файла test_cases.txt.

Запуск: python test_booking.py
"""

import unittest
import booking_logic as bl


def fresh_state(func):
    """Перед каждым тестом очищаем хранилище записей."""
    def wrapper(*args, **kwargs):
        bl._bookings.clear()
        bl._next_id = 1
        return func(*args, **kwargs)
    return wrapper


class TestBookFunction(unittest.TestCase):
    """TC-01 … TC-04: функция записи на тренировку."""

    @fresh_state
    def test_successful_booking(self):
        """TC-01: корректная заявка принимается, id начинается с 1."""
        result = bl.book("Иванов Пётр", "+79111234567",
                         "Пауэрлифтинг", "2026-12-21")
        self.assertTrue(result["ok"])
        self.assertEqual(result["id"], 1)
        self.assertIn("принята", result["message"])

    @fresh_state
    def test_wrong_weekday_rejected(self):
        """TC-02: запись на несуществующий день отклоняется
        (кроссфит не проводится по понедельникам)."""
        result = bl.book("Сидорова Мария", "+79111234568",
                         "Кроссфит", "2026-12-21")
        self.assertFalse(result["ok"])
        self.assertIn("не проводится", result["message"])
        self.assertEqual(result["id"], None)

    @fresh_state
    def test_unknown_training_rejected(self):
        """TC-03: несуществующий вид тренировки отклоняется."""
        result = bl.book("Смирнов Олег", "+79111234569",
                         "Шахматы", "2026-12-21")
        self.assertFalse(result["ok"])
        self.assertIn("Неизвестный вид тренировки", result["message"])

    @fresh_state
    def test_invalid_date_format_rejected(self):
        """TC-04: некорректный формат даты отклоняется."""
        result = bl.book("Смирнов Олег", "+79111234569",
                         "Йога", "21.12.2026")
        self.assertFalse(result["ok"])
        self.assertIn("ГГГГ-ММ-ДД", result["message"])


class TestCapacityAndCancel(unittest.TestCase):
    """TC-05 … TC-07: вместимость группы и отмена записи."""

    @fresh_state
    def test_phone_validation(self):
        """TC-05: телефон не в формате +7XXXXXXXXXX отклоняется."""
        result = bl.book("Иванов Пётр", "8-911-123-45-67",
                         "Йога", "2026-12-27")
        self.assertFalse(result["ok"])
        self.assertIn("+7", result["message"])

    @fresh_state
    def test_capacity_limit(self):
        """TC-06: вместимость группы йоги (8 человек) не превышается."""
        ok_count = 0
        for i in range(10):
            result = bl.book("Клиент %d" % (i + 1),
                             "+7911000000%d" % i, "Йога", "2026-12-27")
            if result["ok"]:
                ok_count += 1
        self.assertEqual(ok_count, 8)   # ровно capacity
        self.assertIn("Свободных мест", result["message"])

    @fresh_state
    def test_cancel_booking(self):
        """TC-07: после отмены место освобождается и может быть занято."""
        first = bl.book("Иванов Пётр", "+79111234567", "Йога", "2026-12-27")
        ok, msg = bl.cancel(first["id"])
        self.assertTrue(ok)
        self.assertIn("отменена", msg)
        # повторная запись тем же клиентом проходит после отмены первой
        second = bl.book("Иванов Пётр", "+79111234567", "Йога", "2026-12-27")
        self.assertTrue(second["ok"])
        self.assertEqual(second["id"], first["id"] + 1)
        # отмена несуществующей записи возвращает ошибку
        ok, msg = bl.cancel(999)
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main(verbosity=2)
