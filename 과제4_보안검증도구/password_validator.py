#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
과제 4: 보안 검증 도구
목적: 비밀번호의 보안성을 검증하고 개선안을 제시
"""

import sys
import re
from pathlib import Path


# 일반적인 취약한 비밀번호 목록
COMMON_PASSWORDS = {
    'password', 'admin', 'qwerty', '123456', '12345678', 'abc123',
    '1q2w3e4r', 'password123', 'admin123', 'letmein', 'welcome',
    'monkey', 'dragon', 'master', 'sunshine', 'princess'
}

# 연속된 문자 패턴
SEQUENTIAL_PATTERNS = [
    'abcd', 'bcde', 'cdef', 'defg', 'efgh', 'fghi', 'ghij', 'hijk',
    'ijkl', 'jklm', 'klmn', 'lmno', 'mnop', 'nopq', 'opqr', 'pqrs',
    'qrst', 'rstu', 'stuv', 'tuvw', 'uvwx', 'vwxy', 'wxyz',
    '0123', '1234', '2345', '3456', '4567', '5678', '6789',
]


def check_length(password):
    """
    비밀번호 길이를 확인합니다.

    Args:
        password (str): 비밀번호

    Returns:
        dict: {'score': int, 'passed': bool, 'message': str, 'suggestions': list}
    """
    length = len(password)

    if length < 8:
        return {
            'score': 0,
            'passed': False,
            'message': f'길이가 너무 짧습니다 ({length}자)',
            'suggestions': ['최소 10자 이상의 비밀번호를 사용하세요']
        }
    elif length < 10:
        return {
            'score': 10,
            'passed': False,
            'message': f'길이가 권장 기준에 미치지 못합니다 ({length}자)',
            'suggestions': ['10자 이상의 비밀번호를 권장합니다']
        }
    elif length < 12:
        return {
            'score': 20,
            'passed': True,
            'message': f'적절한 길이입니다 ({length}자)',
            'suggestions': []
        }
    else:
        return {
            'score': 30,
            'passed': True,
            'message': f'우수한 길이입니다 ({length}자)',
            'suggestions': []
        }


def check_complexity(password):
    """
    비밀번호 복잡도를 확인합니다.

    Args:
        password (str): 비밀번호

    Returns:
        dict: {'score': int, 'passed': bool, 'message': str, 'suggestions': list}
    """
    has_upper = bool(re.search(r'[A-Z]', password))
    has_lower = bool(re.search(r'[a-z]', password))
    has_digit = bool(re.search(r'\d', password))
    has_special = bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))
    has_korean = bool(re.search(r'[가-힣]', password))

    complexity_count = sum([has_upper, has_lower, has_digit, has_special, has_korean])

    suggestions = []
    if not has_upper and not has_korean:
        suggestions.append('대문자를 포함하세요')
    if not has_lower and not has_korean:
        suggestions.append('소문자를 포함하세요')
    if not has_digit:
        suggestions.append('숫자를 포함하세요')
    if not has_special:
        suggestions.append('특수문자(!@#$%^&* 등)를 포함하세요')

    if complexity_count >= 4:
        return {
            'score': 30,
            'passed': True,
            'message': f'복잡도가 우수합니다 ({complexity_count}가지 유형 포함)',
            'suggestions': suggestions
        }
    elif complexity_count == 3:
        return {
            'score': 20,
            'passed': True,
            'message': f'복잡도가 적절합니다 ({complexity_count}가지 유형 포함)',
            'suggestions': suggestions
        }
    elif complexity_count == 2:
        return {
            'score': 10,
            'passed': False,
            'message': f'복잡도가 낮습니다 ({complexity_count}가지 유형만 포함)',
            'suggestions': suggestions
        }
    else:
        return {
            'score': 0,
            'passed': False,
            'message': f'복잡도가 매우 낮습니다 ({complexity_count}가지 유형만 포함)',
            'suggestions': suggestions
        }


def check_common_patterns(password):
    """
    일반적인 취약 패턴을 확인합니다.

    Args:
        password (str): 비밀번호

    Returns:
        dict: {'score': int, 'passed': bool, 'message': str, 'suggestions': list}
    """
    suggestions = []
    issues = []

    # 소문자로 변환하여 검사
    password_lower = password.lower()

    # 일반적인 취약 비밀번호 체크
    if password_lower in COMMON_PASSWORDS:
        issues.append('일반적으로 많이 사용되는 비밀번호')
        suggestions.append('예측하기 어려운 고유한 비밀번호를 만드세요')

    # 연속된 문자 체크
    for pattern in SEQUENTIAL_PATTERNS:
        if pattern in password_lower:
            issues.append(f'연속된 문자 패턴 포함: {pattern}')
            suggestions.append('연속된 문자나 숫자를 피하세요')
            break

    # 반복 문자 체크
    if re.search(r'(.)\1{2,}', password):
        issues.append('동일 문자가 3회 이상 반복')
        suggestions.append('같은 문자를 연속으로 반복하지 마세요')

    # 단순 키보드 패턴
    keyboard_patterns = ['qwerty', 'asdfg', 'zxcvb', 'qazwsx']
    for pattern in keyboard_patterns:
        if pattern in password_lower:
            issues.append(f'키보드 패턴 포함: {pattern}')
            suggestions.append('키보드 배열 순서를 피하세요')
            break

    # 일반적인 단어 포함 여부
    common_words = ['password', 'admin', 'user', 'login', 'welcome', 'government']
    for word in common_words:
        if word in password_lower:
            issues.append(f'일반적인 단어 포함: {word}')
            suggestions.append('사전에 있는 단어를 그대로 사용하지 마세요')
            break

    if not issues:
        return {
            'score': 20,
            'passed': True,
            'message': '일반적인 취약 패턴이 발견되지 않았습니다',
            'suggestions': []
        }
    elif len(issues) == 1:
        return {
            'score': 10,
            'passed': False,
            'message': f'취약 패턴 발견: {issues[0]}',
            'suggestions': suggestions
        }
    else:
        return {
            'score': 0,
            'passed': False,
            'message': f'여러 취약 패턴 발견 ({len(issues)}개)',
            'suggestions': suggestions
        }


def check_predictability(password):
    """
    예측 가능성을 확인합니다.

    Args:
        password (str): 비밀번호

    Returns:
        dict: {'score': int, 'passed': bool, 'message': str, 'suggestions': list}
    """
    suggestions = []
    issues = []

    # 숫자만으로 구성
    if password.isdigit():
        issues.append('숫자만으로 구성')
        suggestions.append('문자와 숫자, 특수문자를 혼합하세요')

    # 문자만으로 구성 (한글 제외)
    if password.isalpha() and not re.search(r'[가-힣]', password):
        issues.append('영문자만으로 구성')
        suggestions.append('숫자와 특수문자를 추가하세요')

    # 연도 패턴 (2020, 2021, 2022, 2023, 2024 등)
    if re.search(r'20[12]\d', password):
        issues.append('최근 연도 포함')
        suggestions.append('생일, 연도 등 개인정보를 피하세요')

    # 단순한 대체 (a->@, o->0, i->1, e->3)
    simple_substitutions = {
        '@': 'a', '0': 'o', '1': 'i', '3': 'e', '$': 's', '!': 'i'
    }
    decoded = password.lower()
    for special, letter in simple_substitutions.items():
        decoded = decoded.replace(special, letter)

    if decoded in COMMON_PASSWORDS:
        issues.append('단순 문자 대체 사용')
        suggestions.append('단순히 문자를 특수문자로 바꾸는 것은 안전하지 않습니다')

    if not issues:
        return {
            'score': 20,
            'passed': True,
            'message': '예측하기 어려운 비밀번호입니다',
            'suggestions': []
        }
    elif len(issues) == 1:
        return {
            'score': 10,
            'passed': False,
            'message': f'예측 가능성: {issues[0]}',
            'suggestions': suggestions
        }
    else:
        return {
            'score': 0,
            'passed': False,
            'message': f'예측 가능성 높음 ({len(issues)}개 문제)',
            'suggestions': suggestions
        }


def validate_password(password):
    """
    비밀번호를 종합적으로 검증합니다.

    Args:
        password (str): 비밀번호

    Returns:
        dict: 검증 결과
    """
    results = {
        '길이': check_length(password),
        '복잡도': check_complexity(password),
        '패턴': check_common_patterns(password),
        '예측가능성': check_predictability(password),
    }

    # 총점 계산
    total_score = sum(r['score'] for r in results.values())

    # 등급 결정
    if total_score >= 85:
        grade = '매우 강함'
        grade_emoji = '🟢'
    elif total_score >= 70:
        grade = '강함'
        grade_emoji = '🔵'
    elif total_score >= 50:
        grade = '보통'
        grade_emoji = '🟡'
    elif total_score >= 30:
        grade = '약함'
        grade_emoji = '🟠'
    else:
        grade = '매우 약함'
        grade_emoji = '🔴'

    # 모든 제안사항 수집
    all_suggestions = []
    for result in results.values():
        all_suggestions.extend(result['suggestions'])

    # 중복 제거
    unique_suggestions = list(dict.fromkeys(all_suggestions))

    return {
        'password': password,
        'total_score': total_score,
        'max_score': 100,
        'grade': grade,
        'grade_emoji': grade_emoji,
        'details': results,
        'suggestions': unique_suggestions,
        'passed': total_score >= 50
    }


def print_validation_result(result):
    """
    검증 결과를 출력합니다.

    Args:
        result (dict): 검증 결과
    """
    print(f"\n{'=' * 70}")
    print(f"비밀번호: {result['password']}")
    print(f"{'=' * 70}")

    # 점수 및 등급
    score_bar = '█' * (result['total_score'] // 5) + '░' * ((100 - result['total_score']) // 5)
    print(f"\n{result['grade_emoji']} 강도: {result['grade']}")
    print(f"점수: {result['total_score']}/{result['max_score']}")
    print(f"[{score_bar}] {result['total_score']}%")

    # 세부 평가
    print(f"\n📋 세부 평가:")
    for category, detail in result['details'].items():
        status = '✅' if detail['passed'] else '❌'
        print(f"  {status} {category}: {detail['message']} ({detail['score']}점)")

    # 개선 제안
    if result['suggestions']:
        print(f"\n💡 개선 제안:")
        for i, suggestion in enumerate(result['suggestions'], 1):
            print(f"  {i}. {suggestion}")
    else:
        print(f"\n✅ 개선이 필요하지 않습니다. 안전한 비밀번호입니다!")

    print()


def main():
    """메인 함수"""
    # 명령줄 인자 확인
    if len(sys.argv) < 2:
        print("사용법: python password_validator.py <파일경로 또는 비밀번호>")
        print("\n예시:")
        print("  python password_validator.py passwords_to_check.txt")
        print("  python password_validator.py 'MyP@ssw0rd123'")
        sys.exit(1)

    input_arg = sys.argv[1]

    # 파일인지 확인
    if Path(input_arg).exists():
        # 파일에서 비밀번호 읽기
        try:
            with open(input_arg, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except UnicodeDecodeError:
            with open(input_arg, 'r', encoding='cp949') as f:
                lines = f.readlines()

        passwords = []
        for line in lines:
            line = line.strip()
            # 주석이나 빈 줄 제외
            if line and not line.startswith('#'):
                passwords.append(line)

        print(f"\n{'=' * 70}")
        print(f"🔒 비밀번호 보안 검증 보고서")
        print(f"{'=' * 70}")
        print(f"검증 파일: {input_arg}")
        print(f"총 {len(passwords)}개 비밀번호 검증")

        # 각 비밀번호 검증
        results = []
        for password in passwords:
            result = validate_password(password)
            results.append(result)
            print_validation_result(result)

        # 요약 통계
        print(f"{'=' * 70}")
        print(f"📊 요약 통계")
        print(f"{'=' * 70}")

        grade_counts = {}
        for result in results:
            grade = result['grade']
            grade_counts[grade] = grade_counts.get(grade, 0) + 1

        passed = sum(1 for r in results if r['passed'])
        failed = len(results) - passed

        print(f"\n합격: {passed}개 | 불합격: {failed}개")
        print(f"\n등급별 분포:")
        for grade in ['매우 강함', '강함', '보통', '약함', '매우 약함']:
            count = grade_counts.get(grade, 0)
            if count > 0:
                print(f"  {grade}: {count}개")

        avg_score = sum(r['total_score'] for r in results) / len(results)
        print(f"\n평균 점수: {avg_score:.1f}/100")
        print(f"{'=' * 70}\n")

    else:
        # 단일 비밀번호 검증
        password = input_arg
        result = validate_password(password)
        print_validation_result(result)

        if result['passed']:
            print("✅ 이 비밀번호는 정부 보안 기준을 충족합니다.\n")
        else:
            print("❌ 이 비밀번호는 정부 보안 기준을 충족하지 못합니다.\n")


if __name__ == "__main__":
    main()
