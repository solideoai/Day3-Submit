#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
과제 3: 데이터 포맷 변환기
목적: CSV와 JSON 간 상호 변환
"""

import sys
import csv
import json
import argparse
from pathlib import Path


def csv_to_json(csv_file, json_file=None, encoding='utf-8', pretty=True):
    """
    CSV 파일을 JSON 형식으로 변환합니다.
    """
    def _process_row(row):
        processed_row = {}
        for key, value in row.items():
            if value:
                try:
                    processed_row[key] = int(value)
                    continue
                except ValueError:
                    pass
                try:
                    processed_row[key] = float(value)
                    continue
                except ValueError:
                    pass
                processed_row[key] = value
            else:
                processed_row[key] = None
        return processed_row

    data = []
    try:
        with open(csv_file, 'r', encoding=encoding) as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append(_process_row(row))
    except UnicodeDecodeError:
        with open(csv_file, 'r', encoding='cp949') as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append(_process_row(row))

    if json_file is None:
        csv_path = Path(csv_file)
        json_file = csv_path.parent / f"{csv_path.stem}.json"

    with open(json_file, 'w', encoding='utf-8') as f:
        if pretty:
            json.dump(data, f, ensure_ascii=False, indent=2)
        else:
            json.dump(data, f, ensure_ascii=False)

    return json_file, len(data)


def json_to_csv(json_file, csv_file=None, encoding='utf-8', preserve_order=True):
    """
    JSON 파일을 CSV 형식으로 변환합니다.
    """
    with open(json_file, 'r', encoding=encoding) as f:
        data = json.load(f)

    if not isinstance(data, list):
        if isinstance(data, dict):
            data = [data]
        else:
            raise ValueError("JSON 데이터는 리스트 또는 딕셔너리 형식이어야 합니다.")

    if not data:
        raise ValueError("JSON 파일에 데이터가 없습니다.")

    if csv_file is None:
        json_path = Path(json_file)
        csv_file = json_path.parent / f"{json_path.stem}.csv"

    flattened_data = []
    first_keys = []
    for i, item in enumerate(data):
        flattened_item = flatten_dict(item)
        if i == 0 and preserve_order:
            first_keys = list(flattened_item.keys())
        flattened_data.append(flattened_item)

    all_keys = set()
    for item in flattened_data:
        all_keys.update(item.keys())

    if preserve_order and first_keys:
        fieldnames = first_keys + sorted(all_keys - set(first_keys))
    else:
        fieldnames = sorted(all_keys)

    with open(csv_file, 'w', encoding=encoding, newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(flattened_data)

    return csv_file, len(flattened_data)


def flatten_dict(d, parent_key='', sep='_'):
    """
    중첩된 딕셔너리를 평탄화합니다.
    """
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        elif isinstance(v, list):
            items.append((new_key, json.dumps(v, ensure_ascii=False)))
        else:
            items.append((new_key, v))
    return dict(items)


def detect_format(filepath):
    """
    파일 형식을 감지합니다.
    """
    suffix = Path(filepath).suffix.lower()
    if suffix == '.csv':
        return 'csv'
    elif suffix == '.json':
        return 'json'
    else:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                first_char = f.read(1)
                if first_char in ['{', '[']:
                    return 'json'
                else:
                    return 'csv'
        except:
            return None


def validate_data_integrity(original_file, converted_file, original_format):
    """
    변환 후 데이터 무결성을 검증합니다.
    """
    def _read_csv_rows(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return len(list(csv.DictReader(f)))
        except UnicodeDecodeError:
            with open(filepath, 'r', encoding='cp949') as f:
                return len(list(csv.DictReader(f)))

    try:
        if original_format == 'csv':
            original_count = _read_csv_rows(original_file)
        else:
            with open(original_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                original_count = len(data) if isinstance(data, list) else 1

        if original_format == 'csv':
            with open(converted_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                converted_count = len(data) if isinstance(data, list) else 1
        else:
            converted_count = _read_csv_rows(converted_file)

        if original_count == converted_count:
            return True, f"✓ 데이터 무결성 검증 통과 (레코드 수: {original_count}개)"
        else:
            return False, f"✗ 레코드 수 불일치 (원본: {original_count}개, 변환: {converted_count}개)"

    except Exception as e:
        return False, f"✗ 검증 실패: {e}"


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(
        description='CSV와 JSON 파일 형식을 상호 변환합니다.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
예시:
  python format_converter.py government_data.csv --to json
  python format_converter.py data.json --to csv
  python format_converter.py data.csv --to json --output result.json
  python format_converter.py data.json --to csv --no-preserve-order
  python format_converter.py data.csv --to json --validate
        """
    )
    parser.add_argument('input_file', help='변환할 입력 파일 경로')
    parser.add_argument('--to', choices=['json', 'csv', 'JSON', 'CSV'], help='변환할 형식 (지정하지 않으면 자동 결정)')
    parser.add_argument('-o', '--output', help='출력 파일 경로 (지정하지 않으면 자동 생성)')
    parser.add_argument('--encoding', default='utf-8', help='파일 인코딩 (기본: utf-8)')
    parser.add_argument('--no-pretty', action='store_true', help='JSON을 압축 형식으로 저장 (줄바꿈 없음)')
    parser.add_argument('--no-preserve-order', action='store_true', help='JSON to CSV 변환 시 컬럼 순서를 알파벳순으로 정렬')
    parser.add_argument('--validate', action='store_true', help='변환 후 데이터 무결성 검증')
    args = parser.parse_args()

    if not Path(args.input_file).exists():
        print(f"❌ 오류: 파일을 찾을 수 없습니다: {args.input_file}")
        sys.exit(1)

    input_format = detect_format(args.input_file)
    if input_format is None:
        print(f"❌ 오류: 파일 형식을 감지할 수 없습니다: {args.input_file}")
        sys.exit(1)

    if args.to:
        output_format = args.to.lower()
    else:
        output_format = 'json' if input_format == 'csv' else 'csv'

    if input_format == output_format:
        print(f"❌ 오류: 입력과 출력 형식이 동일합니다 ({input_format})")
        sys.exit(1)

    print(f"\n🔄 {input_format.upper()} → {output_format.upper()} 변환 중...\n")
    try:
        if input_format == 'csv' and output_format == 'json':
            result_file, record_count = csv_to_json(
                args.input_file, args.output, args.encoding, pretty=not args.no_pretty
            )
        elif input_format == 'json' and output_format == 'csv':
            result_file, record_count = json_to_csv(
                args.input_file, args.output, args.encoding, preserve_order=not args.no_preserve_order
            )
        else:
            print(f"❌ 오류: {input_format}에서 {output_format}로의 변환은 지원되지 않습니다.")
            sys.exit(1)

        print(f"✅ 변환 완료!")
        print(f"   입력: {args.input_file}")
        print(f"   출력: {result_file}")
        print(f"   레코드 수: {record_count}개")

        if args.validate:
            print("\n📋 데이터 무결성 검증 중...")
            success, message = validate_data_integrity(args.input_file, result_file, input_format)
            print(f"   {message}")
            if not success:
                sys.exit(1)

    except Exception as e:
        print(f"❌ 오류: 변환 중 문제가 발생했습니다: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    print()


if __name__ == "__main__":
    main()
