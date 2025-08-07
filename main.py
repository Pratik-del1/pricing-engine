
from fastapi import FastAPI, Query
from pydantic import BaseModel
from app.semantic_search import semantic_material_search
from app.quote_generator import generate_quote
from app.feedback_handler import store_feedback

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Donizo Smart Pricing API is running"}

@app.get("/material-price")
def get_material_price(query: str, region: str = Query(None), unit: str = Query(None), quality_score: int = Query(None)):
    return semantic_material_search(query, region=region, unit=unit, quality_score=quality_score)

class TranscriptInput(BaseModel):
    transcript: str

@app.post("/generate-proposal")
def generate_proposal(input_data: TranscriptInput):
    return generate_quote(input_data.transcript)

class FeedbackInput(BaseModel):
    task_id: str
    quote_id: str
    user_type: str
    verdict: str
    comment: str

@app.post("/feedback")
def post_feedback(feedback: FeedbackInput):
    return store_feedback(feedback.dict())
