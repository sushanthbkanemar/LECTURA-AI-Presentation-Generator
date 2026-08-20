import requests
import sys

try:
    with open("uploads/software.pdf", "rb") as f:
        resp = requests.post("http://localhost:5000/generate", files={"pdf": f}, data={"generation_mode": "both"})
    print("STATUS:", resp.status_code)
    print("BODY:", resp.text)
except Exception as e:
    print("ERROR:", e)
