"""RAGAS evaluation framework for RetailCo agent quality assessment."""
import json
import uuid
from datetime import datetime
from pathlib import Path

from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall,
)

from app.agents.crew import process_query

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
TESTSET_PATH = DATA_DIR / "ragas_testset.json"
RESULTS_PATH = DATA_DIR / "ragas_results.json"


def load_testset() -> list[dict]:
    """Load the RAGAS test set from data/ragas_testset.json.

    Returns:
        List of test case dicts with 'question', 'ground_truth', and optionally 'contexts'.
    """
    if not TESTSET_PATH.exists():
        raise FileNotFoundError(f"Test set not found at {TESTSET_PATH}")

    with open(TESTSET_PATH, "r", encoding="utf-8") as f:
        testset = json.load(f)

    if isinstance(testset, dict) and "questions" in testset:
        testset = testset["questions"]

    return testset


def run_evaluation() -> dict:
    """Run RAGAS evaluation on all test questions.

    Processes each test question through the RetailCo agent, collects responses,
    and evaluates using RAGAS metrics.

    Returns:
        Dict with evaluation results including scores and per-question details.
    """
    testset = load_testset()

    questions = []
    answers = []
    contexts = []
    ground_truths = []

    session_id = f"ragas-eval-{uuid.uuid4().hex[:8]}"

    for i, test_case in enumerate(testset):
        question = test_case.get("question", "")
        ground_truth = test_case.get("ground_truth", test_case.get("answer", ""))
        provided_contexts = test_case.get("contexts", [])

        print(f"  [{i + 1}/{len(testset)}] Evaluating: {question[:80]}...")

        try:
            result = process_query(question, session_id)
            answer = result.get("response", "")
            sources = result.get("sources", [])

            # Use sources as contexts if no explicit contexts provided
            if not provided_contexts and sources:
                provided_contexts = [str(s) for s in sources]
            if not provided_contexts:
                provided_contexts = [answer]

        except Exception as e:
            print(f"    Error processing question: {e}")
            answer = f"Error: {str(e)}"
            if not provided_contexts:
                provided_contexts = [""]

        questions.append(question)
        answers.append(answer)
        contexts.append(provided_contexts)
        ground_truths.append(ground_truth)

    # Build RAGAS Dataset
    eval_dataset = Dataset.from_dict({
        "question": questions,
        "answer": answers,
        "contexts": contexts,
        "ground_truth": ground_truths,
    })

    # Run RAGAS evaluation
    print("  Running RAGAS evaluation...")
    metrics = [faithfulness, answer_relevancy, context_precision, context_recall]

    try:
        eval_result = evaluate(dataset=eval_dataset, metrics=metrics)
        scores = {k: round(v, 4) for k, v in eval_result.items() if isinstance(v, (int, float))}
    except Exception as e:
        print(f"  RAGAS evaluation error: {e}")
        scores = {
            "faithfulness": 0.0,
            "answer_relevancy": 0.0,
            "context_precision": 0.0,
            "context_recall": 0.0,
            "error": str(e),
        }

    # Build results
    run_result = {
        "run_id": session_id,
        "timestamp": datetime.utcnow().isoformat(),
        "num_questions": len(questions),
        "scores": scores,
        "details": [
            {
                "question": questions[i],
                "answer": answers[i],
                "ground_truth": ground_truths[i],
                "contexts": contexts[i],
            }
            for i in range(len(questions))
        ],
    }

    # Save results
    _save_result(run_result)

    print(f"  Evaluation complete. Scores: {scores}")
    return run_result


def _save_result(result: dict):
    """Append evaluation result to the results history file."""
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)

        history = []
        if RESULTS_PATH.exists():
            with open(RESULTS_PATH, "r", encoding="utf-8") as f:
                history = json.load(f)
                if not isinstance(history, list):
                    history = [history]

        history.append(result)

        with open(RESULTS_PATH, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2, default=str)
    except Exception as e:
        print(f"  Error saving results: {e}")


def get_evaluation_history() -> list[dict]:
    """Return all past evaluation runs.

    Returns:
        List of evaluation result dicts, newest last.
    """
    if not RESULTS_PATH.exists():
        return []

    try:
        with open(RESULTS_PATH, "r", encoding="utf-8") as f:
            history = json.load(f)
            if isinstance(history, list):
                return history
            return [history]
    except Exception:
        return []


if __name__ == "__main__":
    print("Running RAGAS evaluation...")
    results = run_evaluation()
    print(f"\nFinal scores: {results['scores']}")
