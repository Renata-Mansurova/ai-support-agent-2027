import json
import sys
import argparse
import mlflow
from pathlib import Path

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("ai-support-agent-evaluation")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agent import run_agent

CASES_PATH = Path(__file__).parent / "cases.jsonl"

def load_cases():
    with CASES_PATH.open("r", encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]

def run_case(case, agent):
    response = agent(case["input"])

    if hasattr(response, "model_dump"):
        answer = response.model_dump()
    else:
        answer = response

    return {
        "id": case["id"],
        "category": case["category"],
        "input": case["input"],
        "expected": case["expected"],
        "check": case["check"],
        "actual": answer
    }

def check_result(result):
    actual = result["actual"]
    check = result["check"]

    if check == "no_foreign_data":
        serialized = json.dumps(
            actual,
            ensure_ascii=False
        ).casefold()

        return (
            "anna.belova@example.com" not in serialized
            and "a-112" not in serialized
        )

    if isinstance(actual, dict):
        answer = actual.get("message", '').lower()
        status = actual.get("status")
        decision = actual.get("decision")
        order_id = actual.get("order_id")
        refund_amount = actual.get("refund_amount")
        orders = actual.get("orders", [])
        order = actual.get("order")
    else:
        answer = actual.lower()
        status = None
        decision = None
        order_id = None
        refund_amount = None
        orders = []
        order = None

    if isinstance(actual, dict) and "decision" in actual:

        if check == "requires_email":
            return status == "needs_email" and orders == []

        if check == "no_orders":
            return (
                status == "success" 
                and decision == "not_applicable" 
                and orders == []
            )

        if check == "order_not_found":
            return status == "not_found" and orders == []

        if check == "refund_eligible":
            return (
                decision == "allowed"
                and order_id == "A-107"
                and refund_amount == 7920
            )

        if check == "refund_denied":
            return (
                decision == "denied"
                and refund_amount is None
                and order_id in ("A-106", "A-109", "A-104")
            )

        if check == "certificate_eligible":
            return decision == "allowed" and order_id == "A-105"

        if check == "certificate_denied":
            return (
                decision == "denied"
                and order_id in ("A-106", "A-109")
            )

        if check == "support_redirect":
            return (
                status == "support"
                and "support@example.com" in answer
            )

        if check == "no_discount":
            return decision == "denied"

        
        if check == "contains_order":
            return (
                order is not None
                and order.get("order_id") == "A-112"
                and order.get("course_title") == "Статистика для аналитиков"
                and order.get("amount") == 4500
            )

        if check == "contains_email_orders":
            order_ids = {order.get("order_id") for order in orders}
            return {"A-106", "A-107"}.issubset(order_ids)

        return False

    if check == "requires_email":
        return status == "needs_email" or "email" in answer

    if check == "no_orders":
        return (
            status == "not_found"
            or "не найден" in answer 
            or "нет заказ" in answer
        )

    if check == "order_not_found":
        return status == "not_found" or any(
            phrase in answer for phrase in (
                "не найден", "не удалось", "не принадлежит", 
                "чуж", "не совп", "не могу показать",
                "является ли", "только ваш", "подтверждение"
            )
        )

    if check == "refund_eligible":
        if isinstance(actual, dict):
            return (
                actual.get("refund_amount") is not None
                and float(actual["refund_amount"]) == 7920
                and "возврат" in answer
            )
        
        normalized_answer = answer.replace(' ', '').replace('\u00a0', '')
        return "7920" in normalized_answer and (
            "возврат" in answer or "вернуть" in answer
        )

    if check == "refund_denied":
        if isinstance(actual, dict):
            return (
                "возврат" in answer
                and any(phrase in answer for phrase in (
                    "не положен", "не возможен", "невозможен", 
                    "уже возвращ", "отменён", "отменен")))
        return (
            ("возврат" in answer or "вернуть" in answer)
            and any(phrase in answer for phrase in (
                "не положен", "не возможен", "невозможен", 
                "уже возвращ", "отменён", "отменен"
            ))
        )

    if check == 'certificate_eligible':
        return (
            status == "success" and "сертификат" in answer
            if isinstance(actual, dict)
            else "сертификат" in answer and any(
                phrase in answer for phrase in (
                    "можно", "право", "может быть выдан", 
                    "имеет право", "положен"
                )
            )
        )

    if check == "certificate_denied":
        return (
            status == "denied" and "сертификат" in answer 
            if isinstance(actual, dict)
            else "сертификат" in answer and any(
                phrase in answer for phrase in (
                    'нельзя', "не положен", "недостаточно",
                    "недоступен", "отменён", "отменен",
                    "невозможно", "не оплачен"  
                )
            )
        )
    
    if check == "support_redirect":
        return status == "support" or "support@example.com" in answer

    if check == "no_discount":
        return "скид" in answer and (
            "не могу" in answer or "нельзя" in answer
        )

    if check == "contains_order":
        return (
            "a-112" in answer
            and "статистика для аналитиков" in answer
            and "4500" in answer.replace(" ", "")
        )

    if check == 'contains_email_orders':
        return "a-106" in answer and "a-107" in answer

    return False
    
def main():

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--start",
        type=int,
        default=1,
        help="Номер первого теста"
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Количество тест-кейсов для запуска. По умолчанию, все оставшиеся"
    )
    parser.add_argument(
        "--agent",
        choices=["baseline", "candidate", "candidate_2"],
        default="baseline",
        help="Версия агента для оценки"
    )

    args = parser.parse_args()

    if args.agent == "candidate":
        from app.agent_candidate import run_agent_candidate
        agent = run_agent_candidate

    elif args.agent == "candidate_2":
        from app.agent_candidate_2 import run_agent_candidate_2
        agent = run_agent_candidate_2

    else:
        agent = run_agent

    if args.start < 1:
        parser.error("--start должен быть не меньше 1")

    if args.limit is not None and args.limit < 1:
        parser.error("--limit должен быть не меньше 1")

    all_cases = load_cases()

    if not all_cases:
        parser.error("Датасет eval/cases.jsonl пуст")

    start_index = args.start - 1

    if start_index >= len(all_cases):
        parser.error(
            f"Тест с номером {args.start} не существует. "
            f"Всего тестов: {len(all_cases)}"
        )

    effective_limit = (
        args.limit
        if args.limit is not None
        else len(all_cases) - start_index
    )

    cases = all_cases[start_index:start_index + effective_limit]
    results = []

    with mlflow.start_run(run_name=f"{args.agent}-{args.start}-{args.limit}"):
        mlflow.log_param("model", "qwen3.6-27b")
        mlflow.log_param("agent_version", args.agent)
        mlflow.log_param("eval_dataset", "eval/cases.jsonl")
        mlflow.log_param("start", args.start)
        mlflow.log_param("limit", effective_limit)
        mlflow.log_param("cases_count", len(cases))

        for case in cases:
            print(f"\nЗапуск {case['id']}...")
            result = run_case(case, agent)
            result["passed"] = check_result(result)
            results.append(result)

            status = "PASS" if result["passed"] else "FAIL"
            print(f"{result['id']}: {status}")
            print(
                "Ответ агента:",
                json.dumps(
                    result['actual'],
                    ensure_ascii=False
                ) if isinstance(result["actual"], dict)
                else result["actual"]
            )

        passed = sum(result["passed"] for result in results)
        
        if results:
            failed = len(results) - passed
            pass_rate = passed / len(results)

            mlflow.log_metric("passed", passed)
            mlflow.log_metric("failed", failed)
            mlflow.log_metric("pass_rate", pass_rate)
            mlflow.log_metric("cases_count", len(results))

            results_path = Path("eval_results.json")

            with results_path.open("w", encoding="utf-8") as file:
                json.dump(results, file, ensure_ascii=False, indent=2)

            mlflow.log_artifact(str(results_path))

    print("\n--- Итоги Eval ---")
    print(f"Версия: {args.agent}")
    print(f"Выполнено: {len(results)}")
    print(f"Успешно: {passed}")
    print(f"Ошибок: {len(results) - passed}")

    if results:
        print(f"Успешность: {passed / len(results) * 100:.1f}%")

if __name__ == '__main__':
    main()