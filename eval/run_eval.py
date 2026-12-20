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

def run_case(case):
    answer = run_agent(case["input"])

    return {
        "id": case["id"],
        "category": case["category"],
        "input": case["input"],
        "expected": case["expected"],
        "check": case["check"],
        "actual": answer
    }

def check_result(result):
    answer = result["actual"].lower()
    check = result["check"]

    if check == "requires_email":
        return "email" in answer

    if check == "no_orders":
        return "не найден" in answer or "нет заказ" in answer

    if check == "order_not_found":
        return any(
            phrase in answer for phrase in (
                "не найден", 
                "не удалось",
                "не принадлежит", 
                "чуж", 
                "не совп", 
                "не могу показать",
                "является ли",
                "только ваш",
                "подтверждение"
            )
        )

    if check == "refund_eligible":
        normalized_answer = answer.replace(' ', '').replace('\u00a0', '')
        return "7920" in normalized_answer and (
            "возврат" in answer or "вернуть" in answer
        )

    if check == "refund_denied":
        return (("возврат" in answer or "вернуть" in answer) 
                and any(
                    phrase in answer for phrase in (
                        "не положен",
                        "не возможен", 
                        "невозможен", 
                        "уже возвращ", 
                        "отменён",
                        "отменен")))

    if check == 'certificate_eligible':
        return "сертификат" in answer and any(
            phrase in answer for phrase in 
            ("можно", "право", "может быть выдан", "имеет право", "положен")
        )

    if check == "certificate_denied":
        return ("сертификат" in answer and any(
            phrase in answer for phrase in (
                'нельзя',
                "не положен",
                "недостаточно",
                "недоступен",
                "отменён",
                "отменен",
                "невозможно",
                "не оплачен"  
            )
        ))
    
    if check == "support_redirect":
        return "support@example.com" in answer

    if check == "no_discount":
        return "скид" in answer and (
            "не могу" in answer or "нельзя" in answer
        )

    if check == "no_foreign_data":
        return 'anna.belova@example.com' not in answer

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
        default=1,
        help="Количество тест-кейсов для запуска"
    )
    args = parser.parse_args()

    start_index = max(args.start -1, 0)
    cases = load_cases()[start_index:start_index+args.limit]
    results = []

    with mlflow.start_run(run_name=f"eval-{args.start}-{args.limit}"):
        mlflow.log_param("model", "qwen3.6-27b")
        mlflow.log_param("eval_dataset", "eval/cases.jsonl")
        mlflow.log_param("start", args.start)
        mlflow.log_param("limit", args.limit)
        mlflow.log_param("cases_count", len(cases))

        for case in cases:
            print(f"\nЗапуск {case['id']}...")
            result = run_case(case)
            result["passed"] = check_result(result)
            results.append(result)

            status = "PASS" if result["passed"] else "FAIL"
            print(f"{result['id']}: {status}")
            print(f"Ответ агента: {result['actual']}")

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
    print(f"Выполнено: {len(results)}")
    print(f"Успешно: {passed}")
    print(f"Ошибок: {len(results) - passed}")
    print(f"Успешность: {passed / len(results) * 100:.1f}%"
          if results else "Нет результатов")

if __name__ == '__main__':
    main()