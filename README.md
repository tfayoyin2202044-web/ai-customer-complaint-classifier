AI Customer Complaint Classifier

An LLM-powered customer complaint classification system built with Python, FastAPI and Groq.**
[Automated Tests](https://github.com/tfayoyin2202044-web/ai-customer-complaint-classifier/actions/workflows/tests.yml/badge.svg)

1. Project Overview

Customer support teams receive large volumes of complaints involving payments, deliveries, product issues and other service-related problems. Reviewing these complaints manually can make it difficult to prioritise urgent cases and maintain consistent categorisation.

This project explores how Large Language Models can automate part of this process.

It accepts a customer complaint and produces three structured outputs:

- Category: Identifies the type of complaint.
- Urgency: Determines whether the issue requires low, medium or high priority.
- Summary: Generates a concise description of the customer's problem.

The system exposes this functionality through a REST API built with FastAPI.

2. System Architecture

The application follows a simple processing pipeline:

1. A client submits a complaint through the API.
2. FastAPI validates the incoming request.
3. The complaint is combined with a system prompt containing classification instructions.
4. The Groq-hosted LLM analyses the complaint and generates a response.
5. The response is parsed and validated against a Pydantic schema.
6. A structured JSON response is returned to the client.

Invalid or unusable model responses are handled rather than being blindly returned as successful classifications.

3. Technical Implementation

| Component | Implementation |
|---|---|
| API framework | FastAPI |
| Programming language | Python |
| LLM provider | Groq |
| Model | `openai/gpt-oss-20b` |
| Request/response validation | Pydantic |
| LLM integration | OpenAI-compatible SDK |
| Configuration | Environment variables |

Key engineering decisions

Structured response validation

Pydantic schemas restrict the available complaint categories and urgency levels. This helps prevent unexpected model output from entering the API response.

LLM error handling

The LLM client includes retry handling for selected temporary API failures, along with logging for response latency and token usage.

Prompt engineering

Two prompt versions were developed to investigate how clearer category definitions, urgency criteria and classification rules affect model performance.

Dataset-based evaluation

A labelled dataset of 20 complaints was created to compare model predictions against expected categories and urgency levels.

4. Prompt Engineering Experiment

Rather than relying on one prompt, I developed two versions and compared their performance using the same evaluation dataset.

- Prompt V1: A simpler set of classification instructions with the required JSON response format.
- Prompt V2: More explicit category definitions, urgency criteria and rules designed to reduce assumptions and improve classification consistency.

Comparison results

| Metric | Prompt V1 | Prompt V2 |
|---|---:|---:|
| Successful responses | 95% | 100% |
| Category accuracy | 94.7% | 95.0% |
| Urgency accuracy | 94.7% | 90.0% |
| Average response time | 0.70s | 4.08s |

What the results showed

Prompt V2 achieved a 5 percentage-point improvement in successful responses and a small improvement in category accuracy.

However, urgency accuracy decreased by 4.7 percentage points, while average response time increased by approximately 3.38 seconds.

This demonstrated that adding more detailed instructions did not automatically improve every performance metric.

The experiment highlighted a practical trade-off between response reliability, classification accuracy and latency.

5. Model Evaluation and Error Analysis

The classifier was also evaluated using a 20-complaint labelled dataset.

The recorded evaluation results were:

| Metric | Result |
|---|---:|
| Test cases | 20 |
| Successful responses | 20/20 |
| Category accuracy | 95% |
| Urgency accuracy | 90% |
| Average response time | 0.57s |

Classification errors identified

The evaluation helped identify specific weaknesses:

- Case 6: The model assigned medium urgency instead of high.
- Case 17: The model assigned high urgency instead of medium.
- Case 20: The model classified the complaint as product instead of other.

These errors show why evaluating an LLM requires more than checking whether it returns valid JSON. A response can be structurally correct while still being semantically wrong.

The results also provide specific areas for further prompt refinement and dataset expansion.

Note: The prompt comparison and model evaluation are separate recorded runs. Their latency and accuracy figures should not be treated as one experiment. The evaluation dataset contains only 20 manually labelled examples, so these results are preliminary rather than evidence of production-level performance.*

6. Example API Interaction

Request

```json
{
  "message": "I paid for my laptop three days ago, but the payment was deducted twice and I have not received a refund."
}
```

**Response**

```json
{
  "category": "payment",
  "urgency": "high",
  "summary": "Duplicate payment for laptop, refund not received after three days."
}
```

The API also provides interactive documentation through FastAPI's Swagger interface.

7. Project Structure

```text
app/
├── routers/
│   └── ai.py
├── ai_schemas.py
└── main.py

llm_client.py
prompt_templates.py
prompt_templates_v2.py
compare_prompts.py
evaluate_model.py
evaluate_dataset.py
evaluation_dataset.jsonl
requirements.txt
```

8. Future Development

- Expand the labelled dataset to improve evaluation reliability.
- Investigate the urgency classification errors.
- Experiment with additional models and prompt strategies.
- Introduce automated unit and integration tests.
- Evaluate the system under more realistic customer-support workloads.
- Deploy the API and introduce production monitoring.

9. Technical Skills Demonstrated

Python · REST API Development · FastAPI · LLM Integration · Prompt Engineering · Pydantic Validation · Error Handling · Model Evaluation · Experimentation · JSON Processing
 Reliability and Automated Testing

The application includes automated tests covering:

- API endpoint functionality
- Request validation
- Structured AI response validation
- External AI service failures
- Exponential backoff with jitter
- Retry exhaustion

The test suite uses mocking to simulate AI responses
and connection failures without making external API calls.

Run the tests locally:

```bash
python -m unittest discover -s tests -v
```

 Continuous Integration

GitHub Actions automatically runs the test suite on
every push and pull request in a Linux environment.

 Docker Support

The application can be built and run inside Docker
for a consistent execution environment.

Build the image:

```bash
docker build -t complaint-classifier:1.0 .
```

Run the container:

```bash
docker run -d --name complaint-api -p 127.0.0.1:8000:8000 --env-file .env complaint-classifier:1.0
```