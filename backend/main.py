from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()


class ReviewRequest(BaseModel):
    repository: str = Field(min_length=1)
    pull_request_number: int = Field(gt=0, strict=True)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "ReviewPilot API"}


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/reviews/validate")
def validate_review_request(review: ReviewRequest) -> ReviewRequest:
    return review
