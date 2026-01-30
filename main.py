import uvicorn


if __name__ == "__main__":
    uvicorn.run("app.app:app", host="0.0.0.0", port=8000, reload=True)
    uvicorn.run("omni.app:app", host="0.0.0.0", port=8001, reload=True)