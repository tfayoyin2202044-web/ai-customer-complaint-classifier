import json

from fastapi import APIRouter, HTTPException
from pydantic import ValidationError

from app.ai_schemas import ComplaintRequest, ComplaintResponse
from app.rate_limit import check_rate_limit
from llm_client import ask_ai

from prompt_templates import (
    COMPLAINT_SYSTEM_PROMPT,
    build_complaint_prompt,
)


router = APIRouter(
    prefix="/ai",
    tags=["AI"],
)


@router.post(
    "/classify-complaint",
    response_model=ComplaintResponse,
)
def classify_complaint(request: ComplaintRequest):

    check_rate_limit()

    prompt = (
        COMPLAINT_SYSTEM_PROMPT
        + "\n\n"
        + build_complaint_prompt(request.message)
    )

    ai_response = ask_ai(prompt)

    if not ai_response:
        raise HTTPException(
            status_code=502,
            detail="The AI service failed to generate a response.",
        )

    try:
        result = json.loads(ai_response)
        validated_result = ComplaintResponse(**result)

        return validated_result

    except (json.JSONDecodeError, ValidationError, TypeError):
        raise HTTPException(
            status_code=502,
            detail="The AI returned an invalid response.",
        )