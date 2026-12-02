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

CHARGER_CHECK_INTERVAL = 5
BATTERY_CHECK_INTERVAL = 15
CHARGER_CONFIRMATION_COUNT = 3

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

    # Track the confirmed charger state
    confirmed_charger = charger
    candidate_charger = charger
    confirmation_count = 0

    # Initialize monitoring timers
    last_charger_check = time.monotonic()
    last_battery_check = time.monotonic()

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
            current_time = time.monotonic()

            # Check charger every 5 seconds
            if current_time - last_charger_check >= CHARGER_CHECK_INTERVAL:
                last_charger_check = current_time

                charger = read_value(f"{CHARGER_PATH}/online") == "1"

                if charger == confirmed_charger:
                    confirmation_count = 0

                else:
                    if charger == candidate_charger:
                        confirmation_count += 1
                    else:
                        candidate_charger = charger
                        confirmation_count = 1

                    # Confirm charger state after 3 consecutive readings
                    if confirmation_count >= CHARGER_CONFIRMATION_COUNT:
                        confirmed_charger = charger
                        confirmation_count = 0

                        if confirmed_charger:
                            status = read_value(f"{BATTERY_PATH}/status")

                            send_message(
                                f"POWER CONNECTED\n"
                                f"Battery: {percentage}%\n"
                                f"Status: {status}"
                            )

                        else:
                            send_message(
                                f"POWER DISCONNECTED\n"
                                f"Your server is now running on battery.\n"
                                f"Battery: {percentage}%"
                            )

                        print(
                            f"Charger state changed: "
                            f"{'Connected' if confirmed_charger else 'Disconnected'}"
                        )

            # Check battery every 15 seconds
            if current_time - last_battery_check >= BATTERY_CHECK_INTERVAL:
                last_battery_check = current_time

                percentage = int(read_value(f"{BATTERY_PATH}/capacity"))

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

                print(
                    f"Battery: {percentage}% | "
                    f"Charger: {'Connected' if confirmed_charger else 'Disconnected'}"
                )

        except Exception as error:
            print(f"Monitoring error: {error}")

        time.sleep(1)


if __name__ == "__main__":
    monitor()
