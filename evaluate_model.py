import json
import time

from llm_client import client, MODEL
from prompt_templates import (
    COMPLAINT_SYSTEM_PROMPT,
    build_complaint_prompt
)
from evaluate_dataset import load_dataset


def evaluate_one_case(record):
    """
    Send one customer complaint to the AI
    and evaluate the response.
    """

    messages = [
        {
            "role": "system",
            "content": COMPLAINT_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": build_complaint_prompt(record["message"])
        }
    ]

    start_time = time.perf_counter()

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.2
        )

        duration = time.perf_counter() - start_time

        ai_text = response.choices[0].message.content

        if not ai_text:
            raise ValueError("The AI returned an empty response.")

        # Remove Markdown code fences if the AI includes them
        ai_text = ai_text.strip()

        if ai_text.startswith("```"):
            ai_text = ai_text.replace("```json", "", 1)
            ai_text = ai_text.replace("```", "")
            ai_text = ai_text.strip()

        # Convert the AI's JSON text into a Python dictionary
        ai_result = json.loads(ai_text)

        # Check that the AI returned all required fields
        required_fields = {"category", "urgency", "summary"}

        if not required_fields.issubset(ai_result.keys()):
            raise ValueError("The AI response is missing required fields.")

        # Compare the AI's answers with the expected answers
        category_correct = (
            ai_result["category"] == record["expected_category"]
        )

        urgency_correct = (
            ai_result["urgency"] == record["expected_urgency"]
        )

        return {
            "id": record["id"],
            "category_correct": category_correct,
            "urgency_correct": urgency_correct,
            "category": ai_result["category"],
            "expected_category": record["expected_category"],
            "urgency": ai_result["urgency"],
            "expected_urgency": record["expected_urgency"],
            "summary": ai_result["summary"],
            "duration": duration,
            "error": None
        }

    except Exception as error:
        return {
            "id": record["id"],
            "category_correct": False,
            "urgency_correct": False,
            "category": None,
            "expected_category": record["expected_category"],
            "urgency": None,
            "expected_urgency": record["expected_urgency"],
            "summary": None,
            "duration": None,
            "error": str(error)
        }


def run_evaluation():

    dataset = load_dataset()

    results = []

    print("\nSTARTING AI EVALUATION")
    print("----------------------")
    print("Total test cases:", len(dataset))

    for record in dataset:

        print(f"\nEvaluating test case {record['id']}...")

        result = evaluate_one_case(record)

        results.append(result)

        if result["error"]:
            print("Evaluation failed:", result["error"])
        else:
            print("Category:", result["category"])
            print("Expected category:", result["expected_category"])

            print("Urgency:", result["urgency"])
            print("Expected urgency:", result["expected_urgency"])

            print("Time taken:", round(result["duration"], 2), "seconds")

    # Calculate evaluation statistics

    total_cases = len(results)

    category_correct = sum(
        result["category_correct"] for result in results
    )

    urgency_correct = sum(
        result["urgency_correct"] for result in results
    )

    successful_responses = sum(
        1 for result in results if result["error"] is None
    )

    category_accuracy = (category_correct / total_cases) * 100
    urgency_accuracy = (urgency_correct / total_cases) * 100

    durations = [
        result["duration"]
        for result in results
        if result["duration"] is not None
    ]

    average_latency = (
        sum(durations) / len(durations)
        if durations
        else 0
    )

    # Display final report

    print("\n\nFINAL EVALUATION REPORT")
    print("-----------------------")

    print("Total test cases:", total_cases)
    print("Successful AI responses:", successful_responses)

    print(
        "Category accuracy:",
        round(category_accuracy, 2),
        "%"
    )

    print(
        "Urgency accuracy:",
        round(urgency_accuracy, 2),
        "%"
    )

    print(
        "Average response time:",
        round(average_latency, 2),
        "seconds"
    )

    # Show cases the AI did not classify correctly

    print("\nINCORRECT RESULTS")
    print("-----------------")

    for result in results:

        if (
            not result["category_correct"]
            or not result["urgency_correct"]
            or result["error"]
        ):

            print("\nTest case:", result["id"])

            if result["error"]:
                print("Error:", result["error"])
            else:
                print(
                    "Category:",
                    result["category"],
                    "| Expected:",
                    result["expected_category"]
                )

                print(
                    "Urgency:",
                    result["urgency"],
                    "| Expected:",
                    result["expected_urgency"]
                )


if __name__ == "__main__":
    run_evaluation()