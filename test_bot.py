import json
import urllib.parse
import urllib.request

# Load credentials
with open(".env") as file:
    credentials = dict(
        line.strip().split("=", 1)
        for line in file if "=" in line
    )

BOT_TOKEN = credentials["BOT_TOKEN"]

# Enter your retrieved Chat ID
CHAT_ID = credentials["CHAT_ID"]

# Message
message = "Hello! NightOS is now connected to your Ubuntu server."

# Prepare request
url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

data = urllib.parse.urlencode({
    "chat_id": CHAT_ID,
    "text": message
}).encode()

# Send message
request = urllib.request.Request(url, data=data)

with urllib.request.urlopen(request) as response:
    result = json.loads(response.read())

if result["ok"]:
    print("Message successfully delivered to Telegram!")
else:
    print("Message delivery failed.")
