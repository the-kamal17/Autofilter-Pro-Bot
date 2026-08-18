from flask import Flask
from threading import Thread

app = Flask(__name__)

@app.get("/")
def root():
    return "Royal AutoFilter is running."

@app.get("/health")
def health():
    return {"status": "ok"}

def start_web(port):
    def serve():
        app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)
    Thread(target=serve, daemon=True, name="render-health-server").start()
