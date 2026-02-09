from fastapi import FastAPI
import redis

app = FastAPI()

redis_client = redis.from_url("redis://localhost:6379")

@app.get("/set/{key}/{value}")
def set_key(key: str, value: str):
    redis_client.set(key, value)
    return {"message": f"Key {key} set to {value}"}

@app.get("/get/{key}")
def get_key(key: str):
    value = redis_client.get(key)
    return {"key": key, "value": value}