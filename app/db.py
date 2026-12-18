import sqlite3
from pathlib import Path
from datetime import date

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "shop.db"

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def find_customer(email: str):
    with get_db_connection() as conn:
        customer = conn.execute("SELECT id, name, email FROM customers WHERE email = ?", (email.strip().lower(),)).fetchone()
    
    if customer is None:
        return None

    return dict(customer)

def get_orders(email: str):
    with get_db_connection() as conn:
        orders = conn.execute(
            '''
            SELECT 
            orders.id AS order_id, 
            courses.title AS course_title, 
            orders.amount,
            orders.status,
            orders.created_at,
            orders.progress_pct
            FROM orders 
            JOIN customers ON orders.customer_id = customers.id
            JOIN courses ON orders.course_id = courses.id
            WHERE customers.email = ?
            ORDER BY orders.created_at DESC
            ''',
            (email.strip().lower(),),
        ).fetchall()

    return [dict(order) for order in orders]

def get_customer_order(email: str, order_id: str):
    with get_db_connection() as conn:
        order = conn.execute(
            '''
            SELECT 
            orders.id AS order_id,
            customers.name AS customer_name,
            customers.email,
            courses.title AS course_title, 
            courses.start_date,
            orders.amount,
            orders.status,
            orders.created_at,
            orders.progress_pct,
            orders.comment
            FROM orders 
            JOIN customers ON orders.customer_id = customers.id
            JOIN courses ON orders.course_id = courses.id
            WHERE customers.email = ? AND orders.id = ?
            ''',
            (email.strip().lower(), order_id.strip()),
        ).fetchone()

    if order is None:
        return None

    return dict(order)

def check_if_refund(email: str, order_id: str):
    order = get_customer_order(email, order_id)
    if order is None:
        return {
            "eligible": False,
            "reason": "Заказ не найден или не принадлежит данному покупателю."
        }

    if order["status"] == 'cancelled':
        return {
            "eligible": False,
            "reason": "Заказ отменен. Отменённый заказ не оплачен, возврат невозможен."
        }
    if order["status"] != "paid":
        return {
            "eligible": False,
            "reason": "Заказ не оплачен. Возврат невозможен или уже был осуществлен."
        }
    with get_db_connection() as conn:
        refund = conn.execute(
            '''
            SELECT id 
            FROM refunds 
            WHERE order_id = ?
            ''',
            (order_id,),
        ).fetchone()
    if refund is not None:
        return {
            "eligible": False,
            "reason": "Возврат уже был осуществлен для данного заказа."
        }

    current_date = date(2026, 12, 15)
    start_date = date.fromisoformat(order["start_date"])
    order_date = date.fromisoformat(order["created_at"])

    if current_date < start_date:
        return {
            "eligible": True,
            "amount": order["amount"],
            "reason": "Курс еще не начался. Положен полный возврат."
        }

    if order_date >= date(2026, 12, 1) and order['progress_pct'] < 30:
        return {
            "eligible": True,
            "amount": order["amount"],
            "reason": "Курс уже начался. Заказ оплачен 1 декабря 2026 или позже, пройдено меньше 30% курса. Положен полный возврат"
        }

    return {
        "eligible": False,
        "reason": "Условия возврата не выполнены."
    }

def check_if_certificate(email: str, order_id: str):
    order = get_customer_order(email, order_id)
    if order is None:
        return {
            "eligible": False,
            "reason": "Заказ не найден или не принадлежит данному покупателю."
        }

    if order["status"] != "paid":
        return {
            "eligible": False,
            "reason": "Заказ не оплачен. Сертификат не может быть выдан."
        }

    if order['progress_pct'] < 80:
            return {
                "eligible": False,
                "reason": f"Для получения сертификата необходимо пройти не менее 80% курса. Пройдено {order['progress_pct']}%."
            }
    
    with get_db_connection() as conn:
        certificate = conn.execute(
            '''
            SELECT created_at 
            FROM certificates 
            WHERE order_id = ?
            ''',
            (order_id,),
        ).fetchone()

    if certificate is not None:
        return {
            "eligible": True,
            "already_issued": True,
            "created_at": certificate["created_at"],
            "reason": "Сертификат уже выдан."
        }

    return {
        "eligible": True,
        "already_issued": False,
        "reason": "Сертификат может быть выдан."
    }