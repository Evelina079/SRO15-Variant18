import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from app import app, init_db


class FinanceTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)

        config = patch.dict(app.config, {
            "TESTING": True,
            "DB_PATH": str(Path(folder.name) / "test.db"),
        })
        config.start()
        self.addCleanup(config.stop)

        init_db()
        self.client = app.test_client()

    def add_operation(self, kind, amount, description):
        return self.client.post("/", data={
            "kind": kind,
            "amount": amount,
            "description": description,
        }, follow_redirects=True)

    def test_empty_balance(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Баланс: 0,00 ₸", response.get_data(as_text=True))

    def test_income_and_expense(self):
        self.add_operation("income", "15000", "Оплата услуг")
        response = self.add_operation("expense", "4500", "Материалы")

        page = response.get_data(as_text=True)
        self.assertIn("Оплата услуг", page)
        self.assertIn("Материалы", page)
        self.assertIn("Баланс: 10 500,00 ₸", page)

    def test_decimal_amounts(self):
        self.add_operation("income", "0.10", "Первый доход")
        response = self.add_operation("income", "0.20", "Второй доход")

        self.assertIn("Баланс: 0,30 ₸", response.get_data(as_text=True))

    def test_negative_amount_is_rejected(self):
        self.add_operation("income", "15000", "Оплата услуг")
        response = self.add_operation("expense", "-500", "Ошибочный расход")

        self.assertEqual(response.status_code, 400)
        self.assertIn("Введи положительную сумму", response.get_data(as_text=True))

        page = self.client.get("/").get_data(as_text=True)
        self.assertIn("Баланс: 15 000,00 ₸", page)
        self.assertNotIn("Ошибочный расход", page)


if __name__ == "__main__":
    unittest.main()