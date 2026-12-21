from pathlib import Path
import json

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EVAL_FILE = PROJECT_ROOT / "eval" / "cases.jsonl"
DB_FILE = PROJECT_ROOT / "data" / "shop.db"

def prepare():
    if not DB_FILE.exists():
        raise FileNotFoundError(f"База данных не найдена")

    if not EVAL_FILE.exists():
        raise FileNotFoundError(f"Eval-набор не найден: {EVAL_FILE}")

    with EVAL_FILE.open("r", encoding="utf-8") as file:
        cases = [json.loads(line) for line in file if line.strip()]

    if not cases:
        raise ValueError("Eval-набор пуст")

    print(f"База данных найдена: {DB_FILE}")
    print(f"\nEval-набор подготовлен: {len(cases)} тест-кейсов")

    return cases

if __name__ == "__main__":
    prepare()