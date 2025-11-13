def validate_korean_id(id_number):
    """데이터의 유효성을 검증합니다.

    Args:
        id_number (type): id_number 설명

    Returns:
        type: 반환값 설명
    """
    id_number = id_number.replace('-', '')
    if len(id_number) != 13:
        return False

    multipliers = [2, 3, 4, 5, 6, 7, 8, 9, 2, 3, 4, 5]
    check_sum = 0

    for i in range(12):
        check_sum += int(id_number[i]) * multipliers[i]

    check_digit = (11 - (check_sum % 11)) % 10
    return check_digit == int(id_number[12])

def mask_sensitive_data(text, pattern_type):
    """데이터를 마스킹합니다.

    Args:
        text (type): text 설명
        pattern_type (type): pattern_type 설명

    Returns:
        type: 반환값 설명
    """
    import re

    patterns = {
        'phone': r'(\d{3})[-.]?(\d{4})[-.]?(\d{4})',
        'email': r'([a-zA-Z0-9._%+-]+)@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
        'card': r'(\d{4})[-\s]?(\d{4})[-\s]?(\d{4})[-\s]?(\d{4})'
    }

    if pattern_type not in patterns:
        return text

    pattern = patterns[pattern_type]

    if pattern_type == 'phone':
        return re.sub(pattern, r'\1-****-****', text)
    elif pattern_type == 'email':
        return re.sub(pattern, lambda m: m.group(1)[:3] + '***@' + m.group(2), text)
    elif pattern_type == 'card':
        return re.sub(pattern, r'\1-****-****-\4', text)

    return text

def analyze_log_file(filepath):
    """데이터를 분석합니다.

    Args:
        filepath (type): filepath 설명

    Returns:
        type: 반환값 설명
    """
    stats = {
        'total': 0,
        'info': 0,
        'warning': 0,
        'error': 0,
        'critical': 0
    }

    with open(filepath, 'r') as f:
        for line in f:
            stats['total'] += 1
            if 'INFO' in line:
                stats['info'] += 1
            elif 'WARNING' in line:
                stats['warning'] += 1
            elif 'ERROR' in line:
                stats['error'] += 1
            elif 'CRITICAL' in line:
                stats['critical'] += 1

    return stats
