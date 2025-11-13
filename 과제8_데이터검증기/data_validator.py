#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
과제 8: 데이터 검증기
목적: 입력 데이터의 유효성을 검사하고 보고
"""

import sys
import json
import re
from pathlib import Path
from collections import defaultdict, Counter


def validate_email(email):
    """
    이메일 주소의 유효성을 검증합니다.

    Args:
        email (str): 이메일 주소

    Returns:
        bool: 유효 여부
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone):
    """
    전화번호의 유효성을 검증합니다.

    Args:
        phone (str): 전화번호

    Returns:
        bool: 유효 여부
    """
    # 한국 전화번호 형식
    pattern = r'^0\d{1,2}-?\d{3,4}-?\d{4}$'
    return bool(re.match(pattern, phone))


def validate_employee_data(data, departments, salary_range):
    """
    직원 데이터를 검증합니다.

    Args:
        data (dict): 검증할 데이터
        departments (list): 유효한 부서 목록
        salary_range (dict): 급여 범위

    Returns:
        dict: 검증 결과
    """
    employees = data.get('employees', [])

    errors = []
    warnings = []
    seen_ids = {}

    for idx, employee in enumerate(employees, 1):
        emp_id = employee.get('id', '')
        name = employee.get('name', '')
        email = employee.get('email', '')
        phone = employee.get('phone', '')
        department = employee.get('department', '')
        salary = employee.get('salary')

        # ID 검증
        if not emp_id:
            errors.append({
                'index': idx,
                'field': 'id',
                'value': emp_id,
                'issue': 'ID가 비어있습니다.',
                'suggestion': '유효한 직원 ID를 입력하세요.'
            })
        elif emp_id in seen_ids:
            errors.append({
                'index': idx,
                'field': 'id',
                'value': emp_id,
                'issue': f'중복된 ID입니다. (첫 번째 출현: 직원 #{seen_ids[emp_id]})',
                'suggestion': '고유한 ID를 사용하세요.'
            })
        else:
            seen_ids[emp_id] = idx

        # 이름 검증
        if not name or not name.strip():
            errors.append({
                'index': idx,
                'field': 'name',
                'value': name,
                'issue': '이름이 비어있습니다.',
                'suggestion': '직원 이름을 입력하세요.'
            })
        elif len(name) < 2:
            warnings.append({
                'index': idx,
                'field': 'name',
                'value': name,
                'issue': '이름이 너무 짧습니다.',
                'suggestion': '전체 이름을 입력하세요.'
            })

        # 이메일 검증
        if not email:
            errors.append({
                'index': idx,
                'field': 'email',
                'value': email,
                'issue': '이메일이 비어있습니다.',
                'suggestion': '유효한 이메일 주소를 입력하세요.'
            })
        elif not validate_email(email):
            errors.append({
                'index': idx,
                'field': 'email',
                'value': email,
                'issue': '유효하지 않은 이메일 형식입니다.',
                'suggestion': '올바른 이메일 형식(예: user@example.com)을 사용하세요.'
            })

        # 전화번호 검증
        if not phone:
            errors.append({
                'index': idx,
                'field': 'phone',
                'value': phone,
                'issue': '전화번호가 비어있습니다.',
                'suggestion': '유효한 전화번호를 입력하세요.'
            })
        elif not validate_phone(phone):
            errors.append({
                'index': idx,
                'field': 'phone',
                'value': phone,
                'issue': '유효하지 않은 전화번호 형식입니다.',
                'suggestion': '올바른 전화번호 형식(예: 010-1234-5678)을 사용하세요.'
            })

        # 부서 검증
        if not department:
            errors.append({
                'index': idx,
                'field': 'department',
                'value': department,
                'issue': '부서가 비어있습니다.',
                'suggestion': '유효한 부서를 선택하세요.'
            })
        elif department not in departments:
            errors.append({
                'index': idx,
                'field': 'department',
                'value': department,
                'issue': f'유효하지 않은 부서입니다. (유효한 부서: {", ".join(departments)})',
                'suggestion': f'다음 중 하나를 선택하세요: {", ".join(departments)}'
            })

        # 급여 검증
        if salary is None or salary == '':
            errors.append({
                'index': idx,
                'field': 'salary',
                'value': salary,
                'issue': '급여가 비어있습니다.',
                'suggestion': '유효한 급여를 입력하세요.'
            })
        elif not isinstance(salary, (int, float)):
            errors.append({
                'index': idx,
                'field': 'salary',
                'value': salary,
                'issue': '급여가 숫자가 아닙니다.',
                'suggestion': '숫자 형식으로 급여를 입력하세요.'
            })
        else:
            if salary < 0:
                errors.append({
                    'index': idx,
                    'field': 'salary',
                    'value': salary,
                    'issue': '급여가 음수입니다.',
                    'suggestion': '양수 값을 입력하세요.'
                })
            elif salary < salary_range['min']:
                warnings.append({
                    'index': idx,
                    'field': 'salary',
                    'value': salary,
                    'issue': f'급여가 최소 범위({salary_range["min"]:,}원)보다 낮습니다.',
                    'suggestion': f'급여 범위를 확인하세요. (최소: {salary_range["min"]:,}원)'
                })
            elif salary > salary_range['max']:
                warnings.append({
                    'index': idx,
                    'field': 'salary',
                    'value': salary,
                    'issue': f'급여가 최대 범위({salary_range["max"]:,}원)를 초과합니다.',
                    'suggestion': f'급여 범위를 확인하세요. (최대: {salary_range["max"]:,}원)'
                })

    return {
        'errors': errors,
        'warnings': warnings,
        'total_records': len(employees),
        'valid_records': len(employees) - len(set(e['index'] for e in errors))
    }


def print_validation_report(result, filename):
    """
    검증 결과를 출력합니다.

    Args:
        result (dict): 검증 결과
        filename (str): 파일명
    """
    errors = result['errors']
    warnings = result['warnings']
    total = result['total_records']
    valid = result['valid_records']

    print("\n" + "=" * 80)
    print("✅ 데이터 검증 보고서")
    print("=" * 80)
    print(f"파일: {filename}")
    print(f"총 레코드: {total}개")
    print(f"유효한 레코드: {valid}개")
    print(f"오류가 있는 레코드: {total - valid}개")
    print("=" * 80)

    # 오류 출력
    if errors:
        print(f"\n❌ 오류 ({len(errors)}건)")
        print("-" * 80)

        # 레코드별로 그룹화
        errors_by_index = defaultdict(list)
        for error in errors:
            errors_by_index[error['index']].append(error)

        for idx in sorted(errors_by_index.keys()):
            record_errors = errors_by_index[idx]
            print(f"\n직원 #{idx}:")
            for i, err in enumerate(record_errors, 1):
                print(f"  {i}. [{err['field']}] {err['issue']}")
                print(f"     값: {err['value']}")
                print(f"     💡 {err['suggestion']}")
    else:
        print("\n✅ 오류가 없습니다!")

    # 경고 출력
    if warnings:
        print(f"\n⚠️  경고 ({len(warnings)}건)")
        print("-" * 80)

        # 레코드별로 그룹화
        warnings_by_index = defaultdict(list)
        for warning in warnings:
            warnings_by_index[warning['index']].append(warning)

        for idx in sorted(warnings_by_index.keys()):
            record_warnings = warnings_by_index[idx]
            print(f"\n직원 #{idx}:")
            for i, warn in enumerate(record_warnings, 1):
                print(f"  {i}. [{warn['field']}] {warn['issue']}")
                print(f"     값: {warn['value']}")
                print(f"     💡 {warn['suggestion']}")
    else:
        print("\n✅ 경고가 없습니다!")

    # 통계
    print(f"\n📊 통계")
    print("-" * 80)

    if errors:
        # 필드별 오류 집계
        error_by_field = Counter(e['field'] for e in errors)
        print("\n필드별 오류:")
        for field, count in error_by_field.most_common():
            print(f"  {field:15} : {count}건")

    print("\n" + "=" * 80 + "\n")


def main():
    """메인 함수"""
    # 명령줄 인자 확인
    if len(sys.argv) < 2:
        print("사용법: python data_validator.py <JSON파일>")
        print("\n예시:")
        print("  python data_validator.py validation_data.json")
        sys.exit(1)

    json_file = sys.argv[1]

    # 파일 존재 확인
    if not Path(json_file).exists():
        print(f"❌ 오류: 파일을 찾을 수 없습니다: {json_file}")
        sys.exit(1)

    # JSON 파일 읽기
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"❌ 오류: JSON 파싱 실패: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 오류: 파일을 읽을 수 없습니다: {e}")
        sys.exit(1)

    # 데이터 구조 확인
    if 'employees' not in data:
        print("❌ 오류: 'employees' 필드가 없습니다.")
        sys.exit(1)

    departments = data.get('departments', [])
    salary_range = data.get('salary_range', {'min': 0, 'max': float('inf')})

    # 검증 실행
    try:
        result = validate_employee_data(data, departments, salary_range)

        # 결과 출력
        print_validation_report(result, Path(json_file).name)

        # 종료 코드 (오류가 있으면 1)
        if result['errors']:
            sys.exit(1)

    except Exception as e:
        print(f"\n❌ 오류: 검증 중 문제가 발생했습니다: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
