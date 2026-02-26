import re


def validate_ip(ip_address):
    """Валидация IP-адреса без side effects"""
    pattern = r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9]?[0-9])\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9]?[0-9])\b'
    return bool(re.match(pattern, ip_address))

def user_input_regex():
    """Только обработка ввода/вывода"""
    while True:
        try:
            quantity = int(input('Введите количество IP-адресов: '))
            for i in range(quantity):
                ip = input('Введите IP-адрес: ')
                if validate_ip(ip):
                    print('Корректный IP!')
                else:
                    print('Некорректный IP!')
            break
        except ValueError:
            print('Введите число!')