import requests

url = "http://127.0.0.1:8000/api/signup/"   # <-- Correct URL

data = {
    "name": "Masroor Khan",
    "email": "masroor@example.com",
    "password": "yourpassword123"
}

response = requests.post(url, json=data)

print("Status Code:", response.status_code)
try:
    print("Response Data:", response.json())
except Exception as e:
    print("Raw Response Text:", response.text)
