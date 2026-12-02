# NightOS

NightOS is a Python-based battery and power monitoring system designed for Ubuntu Linux.

It monitors battery levels and charger status, then sends real-time notifications through a Telegram bot whenever a power event occurs.

## Features

- **Battery Monitoring:** Periodically checks the system's battery percentage.
- **Charger Detection:** Detects when external power is connected or disconnected.
- **Low Battery Alerts:** Sends a warning when the battery level falls below 20%.
- **Telegram Notifications:** Delivers monitoring updates and alerts through Telegram.
- **Automatic Startup:** Can run as a systemd service, allowing monitoring to start automatically when the system boots.

## Requirements

- Ubuntu Linux or a compatible Linux distribution.
- Python 3.
- A Telegram account.
- A Telegram bot created using [BotFather](https://t.me/BotFather).
- Your Telegram Bot Token and Chat ID.

NightOS uses Python's standard library and does not require additional Python packages.

## Installation and Configuration

### 1. Clone the repository

```bash
git clone https://github.com/princeenyamgeraldo/NightOS.git
cd NightOS
```

### 2. Create the environment file

Copy the example configuration:

```bash
cp .env.example .env
```

Restrict access to the credentials file:

```bash
chmod 600 .env
```

### 3. Configure Telegram credentials

Open the environment file:

```bash
nano .env
```

Enter your Telegram credentials:

```env
BOT_TOKEN=your_telegram_bot_token
CHAT_ID=your_telegram_chat_id
```

Replace the placeholder values with your actual credentials.

Save and close the file.

**Important:** Never share your `.env` file or upload it to GitHub.

### 4. Test the Telegram connection

Run the test script:

```bash
python3 test_bot.py
```

If successful, you should receive a Telegram message confirming the connection.

Expected terminal output:

```text
Message successfully delivered to Telegram!
```

### 5. Start the battery monitor

Run the monitoring script:

```bash
python3 battery_monitor.py
```

NightOS will:

- Check the charger connection every 5 seconds.
- Require 3 consecutive readings to confirm a charger state change.
- Check the battery percentage every 15 seconds.
- Send a warning when the battery drops below 20%.
- Send notifications through Telegram when the charger is connected or disconnected.
- Log battery readings and monitoring events.

To stop the monitor, press `Ctrl + C`.

### 6. Run NightOS as a systemd service (Optional)

To start NightOS automatically when the system boots, you can configure a systemd service.

Create a service file:

```bash
sudo nano /etc/systemd/system/nightos-battery.service
```

Add the following configuration:

```ini
[Unit]
Description=NightOS Battery Monitor
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=YOUR_LINUX_USERNAME
WorkingDirectory=/path/to/NightOS
ExecStart=/usr/bin/python3 /path/to/NightOS/battery_monitor.py
Restart=on-failure
RestartSec=5
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
```

The `PYTHONUNBUFFERED=1` setting ensures that Python writes log messages immediately, allowing systemd to record monitoring activity in real time.

Replace `YOUR_LINUX_USERNAME` and `/path/to/NightOS` with your actual Linux username and project directory.

Save the file, then enable the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now nightos-battery.service
```

Check its status:

```bash
sudo systemctl status nightos-battery.service
```

## Hardware Compatibility

NightOS relies on Linux power supply information exposed through `/sys/class/power_supply/`.

The default configuration uses:

- Battery: `/sys/class/power_supply/BAT0`
- Charger: `/sys/class/power_supply/ADP1`

These paths may differ depending on the hardware and Linux distribution. Users may need to adjust `BATTERY_PATH` and `CHARGER_PATH` in `battery_monitor.py` to match their system.
