import requests


def url_regex(url):
    try:
        data = requests.get(url, timeout=5)
        data.raise_for_status()  # Вызывает исключение для 4xx/5xx статусов
        # ... остальной код
    except requests.exceptions.RequestException:
        return None