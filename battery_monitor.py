import json
import time
import urllib.parse
import urllib.request

# Load credentials
with open(".env") as file:
    credentials = dict(
        line.strip().split("=", 1)
        for line in file if "=" in line
    )

BOT_TOKEN = credentials["BOT_TOKEN"]
CHAT_ID = credentials["CHAT_ID"]

BATTERY_PATH = "/sys/class/power_supply/BAT0"
CHARGER_PATH = "/sys/class/power_supply/ADP1"

CHECK_INTERVAL = 10
LOW_BATTERY_THRESHOLD = 20


def read_value(path):
    with open(path) as file:
        return file.read().strip()


def send_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    data = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": message
    }).encode()

    request = urllib.request.Request(url, data=data)

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.loads(response.read())

        if result["ok"]:
            print("Telegram notification sent.")

    except Exception as error:
        print(f"Notification error: {error}")


def get_battery_status():
    percentage = int(read_value(f"{BATTERY_PATH}/capacity"))
    status = read_value(f"{BATTERY_PATH}/status")
    charger = read_value(f"{CHARGER_PATH}/online") == "1"

    return percentage, status, charger


def monitor():
    percentage, status, charger = get_battery_status()

    previous_charger = charger
    low_battery_alerted = percentage < LOW_BATTERY_THRESHOLD

    print("NightOS Battery Monitor started.")
    print(f"Battery: {percentage}%")
    print(f"Charger connected: {charger}")

    send_message(
        f"NightOS Battery Monitor is now active.\n"
        f"Battery: {percentage}%\n"
        f"Charger: {'Connected' if charger else 'Disconnected'}"
    )

    while True:
        try:
            percentage, status, charger = get_battery_status()

            # Detect charger connection
            if charger and not previous_charger:
                send_message(
                    f"POWER CONNECTED\n"
                    f"Battery: {percentage}%\n"
                    f"Status: {status}"
                )

            # Detect charger disconnection
            elif not charger and previous_charger:
                send_message(
                    f"POWER DISCONNECTED\n"
                    f"Your server is now running on battery.\n"
                    f"Battery: {percentage}%"
                )

            # Detect low battery
            if percentage < LOW_BATTERY_THRESHOLD:
                if not low_battery_alerted:
                    send_message(
                        f"LOW BATTERY WARNING\n"
                        f"Battery level: {percentage}%\n"
                        f"Your server needs external power!"
                    )
                    low_battery_alerted = True

            else:
                low_battery_alerted = False

            previous_charger = charger

            print(
                f"Battery: {percentage}% | "
                f"Status: {status} | "
                f"Charger: {'Connected' if charger else 'Disconnected'}"
            )

        except Exception as error:
            print(f"Monitoring error: {error}")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    monitor()
