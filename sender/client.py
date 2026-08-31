import json
import urllib.request

from sender.config import HTTP_TIMEOUT_SEC, PI_URL


def send_metrics(data):
    payload = json.dumps(data).encode('utf-8')
    req = urllib.request.Request(
        PI_URL,
        data=payload,
        headers={'Content-Type': 'application/json'},
        method='POST',
    )

    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_SEC) as response:
        if response.status == 200:
            print(f'Метрики отправлены: {data}', flush=True)
