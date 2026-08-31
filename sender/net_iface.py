import psutil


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

