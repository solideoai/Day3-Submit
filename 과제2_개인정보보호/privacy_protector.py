#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
과제 2: 개인정보 보호 프로그램
목적: 문서에서 개인정보를 찾아 안전하게 처리
"""

import sys
import re
from pathlib import Path
from datetime import datetime


# 개인정보 패턴 정의
PATTERNS = {
    '주민등록번호': {
        'pattern': r'(\d{6})[-]?(\d{7})',
        'mask_func': lambda m: f"{m.group(1)}-*******",
        'description': '주민등록번호 (YYMMDD-XXXXXXX)',
    },
    '운전면허': {
        'pattern': r'([가-힣]{2}[-]?\d{2}[-]?\d{6}[-]?\d{2})',
        'mask_func': lambda m: f"{m.group(1)[:5]}******-**",
        'description': '운전면허번호',
    },
    '신용카드': {
        'pattern': r'(\d{4})([-\s]?\d{4}[-\s]?\d{4}[-\s]?)(\d{4})',
        'mask_func': lambda m: f"{m.group(1)}-****-****-{m.group(3)}",
        'description': '신용카드 번호 (XXXX-****-XXXX)',
    },
    '여권번호': {
        'pattern': r'([A-Z])(\d{8})',
        'mask_func': lambda m: f"{m.group(1)}********",
        'description': '여권번호 (M12345678)',
    },
    '사업자등록번호': {
        'pattern': r'(\d{3}[-]?\d{2}[-]?\d{5})',
        'mask_func': lambda m: f"{m.group(1)[:3]}-**-*****",
        'description': '사업자등록번호',
    },
    '계좌번호': {
        'pattern': r'((?:국민은행|우리은행|하나은행|신한은행|농협|기업은행)?\s*)(\d{3,6}[-]?\d{2,4}[-]?\d{4,8})',
        'mask_func': lambda m: f"{m.group(1)}{m.group(2)[:3]}-**-******",
        'description': '계좌번호',
    },
    '전화번호': {
        'pattern': r'(0\d{1,2})([-.]?\d{3,4}[-.]?\d{4})',
        'mask_func': lambda m: f"{m.group(1)}-****-****",
        'description': '전화번호 (010-XXXX-XXXX)',
    },
    '이메일': {
        'pattern': r'([a-zA-Z0-9._%+-]{3})[a-zA-Z0-9._%+-]*@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
        'mask_func': lambda m: f"{m.group(1)}***@{m.group(2)}",
        'description': '이메일 주소',
    },
}

# 탐지 및 마스킹 순서 정의 (구체적인 것부터 덜 구체적인 순으로)
PROCESSING_ORDER = [
    '주민등록번호', '운전면허', '신용카드', '여권번호', 
    '전화번호', '이메일', '계좌번호', '사업자등록번호'
]


def detect_personal_info(text):
    """
    텍스트에서 개인정보를 탐지합니다.
    중복 탐지를 피하기 위해 탐지된 부분은 다음 탐지에서 제외합니다.
    """
    detected = {}
    temp_text = text

    for info_type in PROCESSING_ORDER:
        info_data = PATTERNS[info_type]
        pattern = info_data['pattern']
        
        # finditer는 match 객체의 iterator를 반환합니다.
        matches = [m.group(0) for m in re.finditer(pattern, temp_text)]

        if matches:
            detected[info_type] = {
                'count': len(matches),
                'samples': matches[:3],
                'description': info_data['description']
            }
            # 중복 탐지를 피하기 위해 탐지된 부분을 특수 문자로 치환
            temp_text = re.sub(pattern, '###DETECTED###', temp_text)
            
    return detected


def mask_personal_info(text):
    """
    텍스트에서 개인정보를 마스킹 처리합니다.
    정의된 순서에 따라 마스킹하여 오작동을 방지합니다.
    """
    masked_text = text
    masking_stats = {}

    # 원본 텍스트를 기반으로 통계를 먼저 계산
    temp_text_for_stats = text
    for info_type in PROCESSING_ORDER:
        info_data = PATTERNS[info_type]
        pattern = info_data['pattern']
        matches = re.findall(pattern, temp_text_for_stats)
        if matches:
            masking_stats[info_type] = len(matches)
            temp_text_for_stats = re.sub(pattern, '###MASKED###', temp_text_for_stats)

    # 실제 마스킹 수행
    for info_type in PROCESSING_ORDER:
        info_data = PATTERNS[info_type]
        pattern = info_data['pattern']
        mask_func = info_data['mask_func']
        masked_text = re.sub(pattern, mask_func, masked_text)

    return masked_text, masking_stats


def print_detection_report(detected_info):
    """
    탐지된 개인정보 보고서를 출력합니다.

    Args:
        detected_info (dict): 탐지된 개인정보 정보
    """
    print("\n" + "=" * 70)
    print("🔍 개인정보 탐지 보고서")
    print("=" * 70)

    if not detected_info:
        print("\n✅ 개인정보가 탐지되지 않았습니다.")
    else:
        print(f"\n⚠️  총 {len(detected_info)}가지 유형의 개인정보가 탐지되었습니다.\n")

        for info_type, info in detected_info.items():
            print(f"📌 {info_type}")
            print(f"   설명: {info['description']}")
            print(f"   탐지 개수: {info['count']}개")
            if info['samples']:
                print(f"   샘플: {', '.join(info['samples'][:2])}")
            print()

    print("=" * 70 + "\n")


def print_masking_report(stats, output_file):
    """
    마스킹 처리 보고서를 출력합니다.

    Args:
        stats (dict): 마스킹 통계
        output_file (str): 출력 파일명
    """
    print("\n" + "=" * 70)
    print("🔒 개인정보 마스킹 완료")
    print("=" * 70)

    if not stats:
        print("\n✅ 마스킹할 개인정보가 없습니다.")
    else:
        print(f"\n✅ 총 {len(stats)}가지 유형의 개인정보가 마스킹되었습니다.\n")

        total_masked = 0
        for info_type, count in stats.items():
            print(f"  {info_type}: {count}개")
            total_masked += count

        print(f"\n  💾 총 {total_masked}개 항목이 마스킹되었습니다.")

    print(f"\n  📁 결과 파일: {output_file}")
    print("=" * 70 + "\n")


def main():
    """메인 함수"""
    # 명령줄 인자 확인
    if len(sys.argv) < 2:
        print("사용법: python privacy_protector.py <파일경로> [--detect-only]")
        print("\n옵션:")
        print("  --detect-only  마스킹 없이 탐지만 수행")
        print("\n예시:")
        print("  python privacy_protector.py personal_info_sample.txt")
        print("  python privacy_protector.py personal_info_sample.txt --detect-only")
        sys.exit(1)

    filepath = sys.argv[1]
    detect_only = '--detect-only' in sys.argv

    # 파일 존재 여부 확인
    if not Path(filepath).exists():
        print(f"❌ 오류: 파일을 찾을 수 없습니다: {filepath}")
        sys.exit(1)

    # 파일 읽기
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            text = f.read()
    except UnicodeDecodeError:
        try:
            with open(filepath, 'r', encoding='cp949') as f:
                text = f.read()
        except Exception as e:
            print(f"❌ 오류: 파일을 읽을 수 없습니다: {e}")
            sys.exit(1)
    except Exception as e:
        print(f"❌ 오류: 파일을 읽을 수 없습니다: {e}")
        sys.exit(1)

    # 개인정보 탐지
    detected_info = detect_personal_info(text)
    print_detection_report(detected_info)

    # 탐지만 수행하는 경우
    if detect_only:
        print("ℹ️  --detect-only 옵션이 지정되어 마스킹을 수행하지 않습니다.")
        return

    # 개인정보 마스킹
    masked_text, masking_stats = mask_personal_info(text)

    # 결과 파일 저장
    file_path = Path(filepath)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_filename = f"{file_path.stem}_masked_{timestamp}{file_path.suffix}"
    output_path = file_path.parent / output_filename

    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(masked_text)
    except Exception as e:
        print(f"❌ 오류: 파일을 저장할 수 없습니다: {e}")
        sys.exit(1)

    # 마스킹 보고서 출력
    print_masking_report(masking_stats, output_filename)


if __name__ == "__main__":
    main()
