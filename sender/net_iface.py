import psutil

from sender.config import WIFI_QUALITY_MAX, WIRELESS_PROC_PATH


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


def get_wifi_quality(iface):
    """Качество связи 0–100 из /proc/net/wireless (quality / 70)."""
    if not iface:
        return 0
    try:
        with open(WIRELESS_PROC_PATH, 'r') as f:
            lines = f.readlines()
    except OSError:
        return 0

    for line in lines[2:]:
        parts = line.replace(':', ' ').split()
        if len(parts) < 3 or parts[0] != iface:
            continue
        try:
            quality = float(parts[2].rstrip('.'))
        except ValueError:
            return 0
        return min(100, max(0, round((quality / WIFI_QUALITY_MAX) * 100)))
    return 0

