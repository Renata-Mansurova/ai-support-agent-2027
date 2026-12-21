from prepare import prepare
from evaluate import evaluate
from validate import validate
from register_candidate_2 import register_candidate_2

def run_pipeline():
    print("\nSTAGE 1: PREPARE")
    prepare()

    print("\nSTAGE 2: EVALUATE")
    evaluate()

    print("\nSTAGE 3: VALIDATE")
    is_valid = validate()

    if not is_valid:
        print("\nPIPELINE BLOCKED: quality gate failed")
        return False

    print("\nSTAGE 4: PUBLISH")
    register_candidate_2()
    
    print("\nPIPELINE PASSED")
    return True

if __name__ == "__main__":
    run_pipeline()