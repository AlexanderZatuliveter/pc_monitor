#!/usr/bin/env bash
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Делаем run.sh исполняемым
chmod +x "$DIR/run.sh"

# Создаем папку для пользовательских служб
mkdir -p ~/.config/systemd/user/

cat <<EOF > ~/.config/systemd/user/sysmon.service
[Unit]
Description=System Monitor Data Sender Service
After=network.target

[Service]
Type=simple
Environment=PYTHONUNBUFFERED=1
WorkingDirectory=$DIR
ExecStart=$DIR/run.sh
Restart=on-failure
RestartSec=10s

[Install]
WantedBy=default.target
EOF

# Перезагружаем конфиг systemd, включаем и запускаем службу
systemctl --user daemon-reload
systemctl --user enable sysmon.service
systemctl --user start sysmon.service

echo "Служба sysmon успешно установлена и запущена!"