from validate_ip import validate_ip


def validate_ips_from_user(ip_list):
    """Возвращает результаты валидации вместо печати"""
    results = []
    for ip in ip_list:
        results.append({
            'ip': ip,
            'valid': validate_ip(ip)
        })
    return results