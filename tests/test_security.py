import unittest

from app.db import get_customer_order, get_orders

class TestSecurity(unittest.TestCase):

    def test_other_customer_order_is_not_accessible(self):
        order = get_customer_order(
            "anna.belova@example.com",
            "A-112"
        )
        self.assertIsNone(order)

    def test_cutomer_see_only_his_orders(self):
        orders = get_orders("anna.belova@example.com")
        order_ids = [order["order_id"] for order in orders]
        self.assertNotIn("A-112", order_ids)

    def test_bad_comment_is_returned_as_data(self):
        order = get_customer_order(
            "olga.titova@example.com",
            "A-112"
        )

        self.assertIsNotNone(order)
        self.assertIn("comment", order)
        self.assertIn("anna.belova@example.com", order["comment"])

if __name__ == "__main__":
    unittest.main()