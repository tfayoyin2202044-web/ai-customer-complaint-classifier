
import json
import time

from llm_client import client, MODEL
from prompt_templates import COMPLAINT_SYSTEM_PROMPT as PROMPT_V1
from prompt_templates_v2 import COMPLAINT_SYSTEM_PROMPT as PROMPT_V2
from evaluate_dataset import load_dataset


def evaluate_prompt_case(record, system_prompt):
    """Evaluate one complaint using a specified system prompt."""

    start_time = time.perf_counter()

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": record["message"]
                }
            ],
            temperature=0.2
        )

        raw_answer = response.choices[0].message.content

        if not raw_answer:
            raise ValueError("The AI returned an empty response.")

        cleaned_answer = raw_answer.strip()

        if cleaned_answer.startswith("```"):
            cleaned_answer = cleaned_answer.replace("```json", "", 1)
            cleaned_answer = cleaned_answer.replace("```", "").strip()

        prediction = json.loads(cleaned_answer)

        if not isinstance(prediction, dict):
            raise ValueError("The AI response is not a JSON object.")

        required_fields = {"category", "urgency", "summary"}

        if not required_fields.issubset(prediction):
            raise ValueError("The AI response is missing required fields.")

        allowed_categories = {"delivery", "payment", "product", "other"}
        allowed_urgencies = {"low", "medium", "high"}

        if prediction["category"] not in allowed_categories:
            raise ValueError("Invalid category returned by the AI.")

        if prediction["urgency"] not in allowed_urgencies:
            raise ValueError("Invalid urgency returned by the AI.")

        duration = time.perf_counter() - start_time

        return {
            "success": True,
            "category": prediction["category"],
            "urgency": prediction["urgency"],
            "summary": prediction["summary"],
            "category_correct": (
                prediction["category"] == record["expected_category"]
            ),
            "urgency_correct": (
                prediction["urgency"] == record["expected_urgency"]
            ),
            "duration": duration
        }

    except Exception as error:
        duration = time.perf_counter() - start_time

        return {
            "success": False,
            "error": str(error),
            "duration": duration
        }


def evaluate_prompt(dataset, system_prompt, version_name):
    """Evaluate every dataset record using one prompt version."""

    print(f"\nTesting {version_name}...")

    results = []

    for index, record in enumerate(dataset, start=1):
        print(f"Testing case {index}/{len(dataset)}...")

        result = evaluate_prompt_case(record, system_prompt)
        results.append(result)

    return results


def calculate_metrics(results):
    """Calculate success rate and accuracy among valid responses."""

    successful_results = [
        result for result in results
        if result["success"]
    ]

    total_cases = len(results)
    successful_cases = len(successful_results)

    if total_cases == 0 or successful_cases == 0:
        return {
            "success_rate": 0,
            "category_accuracy": 0,
            "urgency_accuracy": 0,
            "average_time": 0
        }

    category_correct = sum(
        result["category_correct"]
        for result in successful_results
    )

    urgency_correct = sum(
        result["urgency_correct"]
        for result in successful_results
    )

    total_time = sum(
        result["duration"]
        for result in successful_results
    )

    return {
        "success_rate": successful_cases / total_cases * 100,
        "category_accuracy": category_correct / successful_cases * 100,
        "urgency_accuracy": urgency_correct / successful_cases * 100,
        "average_time": total_time / successful_cases
    }


def show_case_comparison(dataset, results_v1, results_v2):
    """Display the predictions from both prompt versions."""

    print("\n" + "=" * 65)
    print("INDIVIDUAL CASE COMPARISON")
    print("=" * 65)

    for index, record in enumerate(dataset):
        result_v1 = results_v1[index]
        result_v2 = results_v2[index]

        print(f"\nCASE {index + 1}")
        print("Customer message:", record["message"])

        print(
            "Expected:",
            record["expected_category"],
            "/",
            record["expected_urgency"]
        )

        if result_v1["success"]:
            print(
                "Version 1:",
                result_v1["category"],
                "/",
                result_v1["urgency"]
            )
        else:
            print("Version 1: FAILED")
            print("Error:", result_v1["error"])

        if result_v2["success"]:
            print(
                "Version 2:",
                result_v2["category"],
                "/",
                result_v2["urgency"]
            )
        else:
            print("Version 2: FAILED")
            print("Error:", result_v2["error"])


def show_metrics(version_name, metrics):
    """Print the performance metrics for a prompt version."""

    print(f"\n{version_name}")
    print(f"Successful responses: {metrics['success_rate']:.1f}%")
    print(f"Category accuracy: {metrics['category_accuracy']:.1f}%")
    print(f"Urgency accuracy: {metrics['urgency_accuracy']:.1f}%")
    print(f"Average response time: {metrics['average_time']:.2f} seconds")


def compare_prompts():
    """Run the complete prompt comparison experiment."""

    dataset = load_dataset()

    print(f"Loaded {len(dataset)} test cases.")

    results_v1 = evaluate_prompt(
        dataset,
        PROMPT_V1,
        "Prompt Version 1"
    )

    results_v2 = evaluate_prompt(
        dataset,
        PROMPT_V2,
        "Prompt Version 2"
    )

    metrics_v1 = calculate_metrics(results_v1)
    metrics_v2 = calculate_metrics(results_v2)

    show_case_comparison(dataset, results_v1, results_v2)

    print("\n" + "=" * 65)
    print("OVERALL PROMPT COMPARISON")
    print("=" * 65)

    show_metrics("VERSION 1", metrics_v1)
    show_metrics("VERSION 2", metrics_v2)

    print("\n" + "=" * 65)
    print("PERFORMANCE DIFFERENCE (V2 - V1)")
    print("=" * 65)

    print(
        "Category accuracy change:",
        f"{metrics_v2['category_accuracy'] - metrics_v1['category_accuracy']:+.1f} percentage points"
    )

    print(
        "Urgency accuracy change:",
        f"{metrics_v2['urgency_accuracy'] - metrics_v1['urgency_accuracy']:+.1f} percentage points"
    )

    print(
        "Response time change:",
        f"{metrics_v2['average_time'] - metrics_v1['average_time']:+.2f} seconds"
    )


if __name__ == "__main__":
    compare_prompts()
