import time

from sender.client import send_metrics
from sender.config import RETRY_INTERVAL_SEC, SAMPLE_INTERVAL_SEC
from sender.metrics import MetricsCollector


def run():
    collector = MetricsCollector()

    while True:
        try:
            data = collector.sample()
            send_metrics(data)
            time.sleep(SAMPLE_INTERVAL_SEC)
        except KeyboardInterrupt:
            print('\nОтправка остановлена.', flush=True)
            break
        except Exception as e:
            print(f'Ошибка связи ({e}). Повторная попытка через 3 сек...', flush=True)
            time.sleep(RETRY_INTERVAL_SEC)


if __name__ == '__main__':
    run()
