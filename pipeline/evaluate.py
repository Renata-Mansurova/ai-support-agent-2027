import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def evaluate():
    for agent in ("baseline", "candidate", "candidate_2"):
        print(f"\nОценка агента: {agent}")

        command = [
            sys.executable,
            str(PROJECT_ROOT / "eval" / "run_eval.py"),
            "--agent", agent,
            "--start", "1",
            "--limit", "20"
        ]

        subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            check=True
        )

    print("\nОценка версий завершена")

if __name__ == "__main__":
    evaluate()