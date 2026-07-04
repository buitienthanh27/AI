import urllib.request
import json
import urllib.error

data = json.dumps({"domain_id": "07-agriculture-eudr", "text": "hello"}).encode()
req = urllib.request.Request("http://127.0.0.1:8000/api/intake", data=data, headers={"Content-Type": "application/json"})

try:
    response = urllib.request.urlopen(req)
    print("STATUS:", response.status)
    print("BODY:", response.read().decode())
except urllib.error.HTTPError as e:
    print("HTTP ERROR:", e.code)
    print("BODY:", e.read().decode())
except Exception as e:
    print("ERROR:", e)
