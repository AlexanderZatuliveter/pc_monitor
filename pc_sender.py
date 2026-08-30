import json
import subprocess
import time
import urllib.request

import psutil

# IP-адрес или mDNS-имя Raspberry Pi Zero
PI_URL = 'http://sysmon.local:5000/'

# Укажите примерную реальную скорость Wi-Fi в Мбит/с для шкалы 0-100%
# Чем ниже значение, тем чувствительнее будет шкала
ESTIMATED_MAX_MBPS = 50.0


def get_gpu_load():
    """Получает % загрузки NVIDIA GPU."""
    try:
        out = subprocess.check_output(
            [
                'nvidia-smi',
                '--query-gpu=utilization.gpu',
                '--format=csv,noheader,nounits',
            ],
            stderr=subprocess.DEVNULL,
            timeout=1,
        )
        return round(float(out.decode('utf-8').strip()))
    except Exception:
        return 0


def get_active_network_interface():
    """Ищет Wi-Fi или любой другой активный сетевой интерфейс."""
    stats = psutil.net_if_stats()

    # 1. Поиск по стандартным Wi-Fi именам (Linux, Windows, macOS)
    for iface in stats:
        iface_lower = iface.lower()
        if (
            iface_lower.startswith(('wlan', 'wl', 'wifi'))
            or 'wi-fi' in iface_lower
            or 'wireless' in iface_lower
        ):
            return iface

    # 2. Запасной вариант: первый активный интерфейс (кроме локального loopback)
    for iface, stat in stats.items():
        if stat.isup and not iface.startswith(('lo', 'Loopback')):
            return iface

    return None


# Определяем интерфейс при старте
wifi_iface = get_active_network_interface()
# print(f'Используется сетевой интерфейс: {wifi_iface}')

prev_time = time.time()
prev_disk = psutil.disk_io_counters()
prev_net = (
    psutil.net_io_counters(pernic=True).get(wifi_iface)
    if wifi_iface
    else None
)

# Первичный вызов для корректного расчета CPU
psutil.cpu_percent()
time.sleep(1)

while True:
    try:
        current_time = time.time()
        dt = current_time - prev_time
        if dt <= 0:
            dt = 1.0

        # --- 1. Загрузка диска (% времени активности) ---
        current_disk = psutil.disk_io_counters()
        disk_load = 0
        if prev_disk and current_disk and hasattr(current_disk, 'busy_time'):
            busy_delta_ms = current_disk.busy_time - prev_disk.busy_time
            disk_load = min(100, round((busy_delta_ms / (dt * 1000.0)) * 100))
        prev_disk = current_disk

        # --- 2. Загрузка Wi-Fi (расчет относительно ESTIMATED_MAX_MBPS) ---
        wifi_load = 0
        if wifi_iface:
            current_net = psutil.net_io_counters(pernic=True).get(wifi_iface)
            if prev_net and current_net:
                bytes_sent = current_net.bytes_sent - prev_net.bytes_sent
                bytes_recv = current_net.bytes_recv - prev_net.bytes_recv
                bytes_per_sec = (bytes_sent + bytes_recv) / dt

                # Перевод байт/сек в Мбит/сек
                mbps = (bytes_per_sec * 8) / 1_000_000

                # Расчет процента загрузки
                calculated_load = (mbps / ESTIMATED_MAX_MBPS) * 100
                wifi_load = min(100, round(calculated_load))

                # Если трафик идет (более 5 КБ/с), но меньше 1% — показываем 1% для наглядности
                if bytes_per_sec > 5000 and wifi_load == 0:
                    wifi_load = 1

            prev_net = current_net

        prev_time = current_time

        data = {
            'cpu': round(psutil.cpu_percent()),
            'gpu': get_gpu_load(),
            'ram': round(psutil.virtual_memory().percent),
            'disk': disk_load,
            'wifi': wifi_load,
        }

        # HTTP POST запрос
        payload = json.dumps(data).encode('utf-8')
        req = urllib.request.Request(
            PI_URL,
            data=payload,
            headers={'Content-Type': 'application/json'},
            method='POST',
        )

        # with urllib.request.urlopen(req, timeout=3) as response:
        #     if response.status == 200:
        #         print(f'Метрики отправлены: {data}')

        time.sleep(1)

    except Exception as e:
        # print(f'Ошибка связи ({e}). Повторная попытка через 3 сек...')
        time.sleep(3)
    except KeyboardInterrupt:
        # print('\nОтправка остановлена.')
        break