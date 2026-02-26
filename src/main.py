import re
import requests
import unittest
from unittest.mock import patch, mock_open, call
from io import StringIO
import sys


# Функция поиска IPv4 через Input с Regex`ом
def  user_input_regex():
    while True:
        quantity = int(input('Введите количество IP-адресов, которые хотели бы проверить : '))
        if bool((re.match(r'[\d]+', str(quantity)))):
            for i in range(quantity):
                data = str(input('Введите IP-адрес : '))
                if bool((re.match(
                        r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9]?[0-9])\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9]?[0-9])\b',
                        data))):
                    print('Данный IP-адрес корректен !')
                    continue
                else:
                    print('Данный IP-адрес некорректен !')
                    continue
            break
        else:
            print('Введите число корректно !')
            continue


# Функция поиска IPv4 через URL с Regex`ом
def url_regex(url):
    data = requests.get(url)
    if data.status_code == 200:
        tables = re.findall(r'<table\sclass="wp-block-table my-ip-table">.*?</table>',
                            data.text, flags=re.DOTALL)

        addresses = re.findall(
            r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9]?[0-9])\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9]?[0-9])\b',
            tables[0], flags=re.DOTALL)
        # 255 - 250      249 - 200       199 - 100   99 - 0
        return addresses

    else:
        return None


class TestUserInputRegex(unittest.TestCase):
    """Тесты для функции user_input_regex"""

    @patch('builtins.input')
    @patch('builtins.print')
    def test_valid_ips(self, mock_print, mock_input):
        """Тестирование корректных IP-адресов"""
        mock_input.side_effect = ['2', '192.168.1.1', '8.8.8.8']

        user_input_regex()

        # Проверяем вызовы print
        calls = mock_print.call_args_list
        self.assertIn(call('Данный IP-адрес корректен !'), calls)
        self.assertEqual(calls.count(call('Данный IP-адрес корректен !')), 2)

    @patch('builtins.input')
    @patch('builtins.print')
    def test_mixed_ips(self, mock_print, mock_input):
        """Тестирование смеси корректных и некорректных IP-адресов"""
        mock_input.side_effect = ['3', '255.255.255.255', '999.999.999.999', '10.0.0.1']

        user_input_regex()

        # Проверяем вызовы print
        calls = mock_print.call_args_list
        self.assertIn(call('Данный IP-адрес корректен !'), calls)
        self.assertIn(call('Данный IP-адрес некорректен !'), calls)
        self.assertEqual(calls.count(call('Данный IP-адрес корректен !')), 2)
        self.assertEqual(calls.count(call('Данный IP-адрес некорректен !')), 1)

    @patch('builtins.input')
    @patch('builtins.print')
    def test_edge_cases(self, mock_print, mock_input):
        """Тестирование граничных случаев IP-адресов"""
        mock_input.side_effect = ['4', '0.0.0.0', '255.255.255.255', '256.256.256.256', '192.168.001.001']

        user_input_regex()

        calls = mock_print.call_args_list
        # 0.0.0.0 и 255.255.255.255 - корректные
        # 256.256.256.256 - некорректный
        # 192.168.001.001 - корректный (ведущие нули разрешены в этом regex)
        self.assertEqual(calls.count(call('Данный IP-адрес корректен !')), 3)
        self.assertEqual(calls.count(call('Данный IP-адрес некорректен !')), 1)

    @patch('requests.get')
    def test_url_regex_success_single_ip(self, mock_get):
        """Тестирование успешного извлечения одного IP-адреса"""
        mock_get.return_value.status_code = 200
        mock_get.return_value.text = '''
        <html>
            <table class="wp-block-table my-ip-table">
                192.168.1.1
            </table>
        </html>
        '''
        expected_ip = ['192.168.1.1']

        result = url_regex('https://itarticle.ru/ipv4-ipv6-network-tables/')

        self.assertEqual(result, expected_ip)
        mock_get.assert_called_once_with('https://itarticle.ru/ipv4-ipv6-network-tables/')

    @patch('requests.get')
    def test_url_regex_success_multiple_ips(self, mock_get):
        """Тестирование успешного извлечения нескольких IP-адресов"""
        mock_get.return_value.status_code = 200
        mock_get.return_value.text = '''
        <html>
            <table class="wp-block-table my-ip-table">
                192.168.1.1
                10.0.0.1
                8.8.8.8
            </table>
        </html>
        '''
        expected_ips = ['192.168.1.1', '10.0.0.1', '8.8.8.8']

        result = url_regex('https://itarticle.ru/ipv4-ipv6-network-tables/')

        self.assertEqual(result, expected_ips)
        mock_get.assert_called_once_with('https://itarticle.ru/ipv4-ipv6-network-tables/')

    @patch('requests.get')
    def test_url_regex_with_invalid_ips_in_text(self, mock_get):
        """Тестирование с некорректными IP в тексте"""
        mock_get.return_value.status_code = 200
        mock_get.return_value.text = '''
        <html>
            <table class="wp-block-table my-ip-table">
                Valid: 192.168.1.1
                Invalid: 999.999.999.999
                Valid: 10.0.0.1
                Text without IP
            </table>
        </html>
        '''
        expected_ips = ['192.168.1.1', '10.0.0.1']  # Только валидные IP

        result = url_regex('https://itarticle.ru/ipv4-ipv6-network-tables/')

        self.assertEqual(result, expected_ips)

    @patch('requests.get')
    def test_url_regex_failure(self, mock_get):
        """Тестирование неудачного запроса"""
        mock_get.return_value.status_code = 404

        result = url_regex('https://itarticle.ru/ipv4-ipv6-network-tables/')

        self.assertIsNone(result)

    def test_ip_regex_pattern(self):
        """Тестирование regex паттерна на различных примерах"""
        pattern = r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9]?[0-9])\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9]?[0-9])\b'

        # Корректные IP-адреса
        valid_ips = [
            '0.0.0.0',
            '255.255.255.255',
            '192.168.1.1',
            '10.0.0.1',
            '8.8.8.8',
            '127.0.0.1',
            '001.002.003.004',  # С ведущими нулями
            '1.1.1.1',
        ]

        # Некорректные IP-адреса
        invalid_ips = [
            '256.256.256.256',
            '999.999.999.999',
            '192.168.1.256',
            '192.168.1',
            '192.168.1.',
            '.192.168.1.1',
            'a.b.c.d',
            '',
        ]

        for ip in valid_ips:
            with self.subTest(ip=ip):
                self.assertTrue(bool(re.match(pattern, ip)), f"IP {ip} должен быть валидным")

        for ip in invalid_ips:
            with self.subTest(ip=ip):
                self.assertFalse(bool(re.match(pattern, ip)), f"IP {ip} должен быть невалидным")


def MAIN():
    print('=' * 35)
    print(' Проверка корректности IP-адресов !')
    print('=' * 35, '\n')

    while True:
        print('1. Пользовательский ввод')
        print('2. Проверка по URL', '\n')
        choice = str(input('Ваш выбор : '))
        if (choice == '1') or (choice == '2'):
            choice = int(choice)
            match choice:
                case 1:
                    user_input_regex()
                    break
                case 2:
                    print('Для проверки работоспособности кода был использован ресурс :',
                          'https://itarticle.ru/ipv4-ipv6-network-tables/', '\n')
                    input('Нажмите Enter, чтобы продолжить \n')
                    print('Найденные IP-адреса :')
                    for adr in (url_regex('https://itarticle.ru/ipv4-ipv6-network-tables/')):
                        print(adr)
                    break
        else:
            print('Введите число корректно !', '\n')
            continue


if __name__ == '__main__':
    # Для запуска тестов используйте:
    # unittest.main()

    # Для запуска основной программы:
    # MAIN()

    MAIN()