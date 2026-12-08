from fastapi import FastAPI
from fastapi.responses import JSONResponse
from schema.user_input import UserInput
from schema.predictionModel import PredictionResponse
from model.predict import predict_output, model, MODEL_VERSION
from config.city_tier import tier_1_cities, tier_2_cities
app = FastAPI()

# Human readable
@app.get("/")
def home():
    return {"message" : "Insurance Premium Prediction API"}

# Machine readable
@app.get("/health")
def health_check():
    return {
        "status" : "OK",
        "Model_version" : MODEL_VERSION,
        "Model_loaded" : model is not None 
    }


@app.post("/predict", response_model=PredictionResponse)
def predict_premium(data:UserInput):

    user_input = {
        "bmi" : data.bmi,
        "age_group" : data.age_group,
        "lifestyle_risk" : data.lifestyle_risk,
        "city_tier" : data.city_tier,
        "income_lpa" : data.income_lpa,
        "occupation" : data.occupation,
    }

    try:
        prediction = predict_output(user_input)
        return JSONResponse(status_code=200, content={"response" : prediction})
    except Exception as e:
        return JSONResponse(status_code=500, content=str(e))

@app.get("/cities")
def city_tiers():
    return {"cities": sorted(set(tier_1_cities + tier_2_cities))}


    
 
