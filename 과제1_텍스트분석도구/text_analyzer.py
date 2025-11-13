#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
과제 1: 텍스트 분석 도구
목적: 한글/영문 텍스트 파일의 통계 정보 추출
"""

import sys
import re
import argparse
from pathlib import Path
from collections import Counter


def analyze_text(text, verbose=False):
    """
    텍스트를 분석하여 통계 정보를 반환합니다.

    Args:
        text (str): 분석할 텍스트
        verbose (bool): 상세 정보 포함 여부

    Returns:
        dict: 통계 정보 (단어 수, 문장 수, 문자 수 등)
    """
    # 빈 파일 체크
    if not text or not text.strip():
        return {
            'is_empty': True,
            'total_chars_with_space': 0,
            'total_chars_without_space': 0,
            'total_lines': 0,
            'non_empty_lines': 0,
            'total_sentences': 0,
            'total_words': 0,
            'korean_words': 0,
            'english_words': 0,
            'number_words': 0,
            'korean_chars': 0,
            'english_chars': 0,
            'number_chars': 0,
        }

    # 문자 수 계산 (공백 포함/제외)
    total_chars_with_space = len(text)
    total_chars_without_space = len(text.replace(' ', '').replace('\n', '').replace('\t', ''))

    # 줄 수 계산
    lines = text.split('\n')
    total_lines = len(lines)
    non_empty_lines = len([line for line in lines if line.strip()])

    # 문장 수 계산 개선 - 숫자 뒤의 .은 제외
    sentence_pattern = r'(?<!\d)[.!?。！?](?!\d)'
    sentences = [s for s in re.split(sentence_pattern, text) if s.strip()]
    total_sentences = len(sentences)

    # 단어 수 계산 개선 - 더 구체적인 숫자 패턴을 앞으로 이동
    words = re.findall(r'\d+(?:\.\d+)?%?|[\w가-힣]+(?:[-/][\w가-힣]+)*', text)
    total_words = len(words)

    # 한글과 영문 단어 구분
    korean_words = [w for w in words if re.search(r'[가-힣]', w)]
    english_words = [w for w in words if re.search(r'[a-zA-Z]', w) and not re.search(r'[가-힣]', w)]
    # 숫자 단어 정의 개선
    number_words = [w for w in words if re.match(r'^\d+(?:\.\d+)?%?$', w) and not re.search(r'[a-zA-Z가-힣]', w)]

    # 한글 음절 수
    korean_chars = len(re.findall(r'[가-힣]', text))
    # 영문 문자 수
    english_chars = len(re.findall(r'[a-zA-Z]', text))
    # 숫자 문자 수
    number_chars = len(re.findall(r'[0-9]', text))

    # 기본 통계
    stats = {
        'is_empty': False,
        'total_chars_with_space': total_chars_with_space,
        'total_chars_without_space': total_chars_without_space,
        'total_lines': total_lines,
        'non_empty_lines': non_empty_lines,
        'total_sentences': total_sentences,
        'total_words': total_words,
        'korean_words': len(korean_words),
        'english_words': len(english_words),
        'number_words': len(number_words),
        'korean_chars': korean_chars,
        'english_chars': english_chars,
        'number_chars': number_chars,
    }

    # 상세 통계 (verbose 모드)
    if verbose and total_words > 0:
        # 평균 단어 길이
        avg_word_length = sum(len(w) for w in words) / len(words)

        # 평균 문장 길이 (단어 수 기준)
        avg_sentence_length = total_words / total_sentences if total_sentences > 0 else 0

        # 단어 빈도 분석 (상위 10개)
        word_counter = Counter(w.lower() for w in words)
        most_common_words = word_counter.most_common(10)

        stats.update({
            'avg_word_length': round(avg_word_length, 2),
            'avg_sentence_length': round(avg_sentence_length, 2),
            'most_common_words': most_common_words,
            'unique_words': len(word_counter),
        })

    return stats


def print_analysis(stats, filename):
    """
    분석 결과를 보기 좋게 출력합니다.

    Args:
        stats (dict): 분석 통계 정보
        filename (str): 분석한 파일명
    """
    print("\n" + "=" * 60)
    print(f"📝 텍스트 분석 결과: {filename}")
    print("=" * 60)

    # 빈 파일 처리
    if stats.get('is_empty', False):
        print("\n⚠️  경고: 파일이 비어있습니다.")
        print("\n" + "=" * 60 + "\n")
        return

    print("\n📊 기본 통계")
    print("-" * 60)
    print(f"  총 줄 수:           {stats['total_lines']:>10,}줄")
    print(f"  내용이 있는 줄:     {stats['non_empty_lines']:>10,}줄")
    print(f"  총 문장 수:         {stats['total_sentences']:>10,}개")
    print(f"  총 단어 수:         {stats['total_words']:>10,}개")

    print("\n📝 문자 통계")
    print("-" * 60)
    print(f"  총 문자 수 (공백 포함):   {stats['total_chars_with_space']:>10,}자")
    print(f"  총 문자 수 (공백 제외):   {stats['total_chars_without_space']:>10,}자")
    print(f"    - 한글:                 {stats['korean_chars']:>10,}자")
    print(f"    - 영문:                 {stats['english_chars']:>10,}자")
    print(f"    - 숫자:                 {stats['number_chars']:>10,}자")

    print("\n🔤 단어 분류")
    print("-" * 60)
    print(f"  한글 단어:          {stats['korean_words']:>10,}개")
    print(f"  영문 단어:          {stats['english_words']:>10,}개")
    print(f"  숫자 단어:          {stats['number_words']:>10,}개")

    # 상세 통계 (verbose 모드)
    if 'avg_word_length' in stats:
        print("\n📈 고급 통계")
        print("-" * 60)
        print(f"  평균 단어 길이:     {stats['avg_word_length']:>10.2f}자")
        print(f"  평균 문장 길이:     {stats['avg_sentence_length']:>10.2f}단어")
        print(f"  고유 단어 수:       {stats['unique_words']:>10,}개")

        if stats.get('most_common_words'):
            print("\n🔝 빈도수 상위 10개 단어")
            print("-" * 60)
            for i, (word, count) in enumerate(stats['most_common_words'], 1):
                print(f"  {i:2d}. {word:20s} {count:>5,}회")

    print("\n" + "=" * 60 + "\n")


def main():
    """메인 함수"""
    # argparse를 사용한 명령줄 인자 파싱
    parser = argparse.ArgumentParser(
        description='텍스트 파일을 분석하여 통계 정보를 제공합니다.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
예시:
  python text_analyzer.py sample.txt
  python text_analyzer.py sample.txt -v
  python text_analyzer.py sample.txt --output result.txt
        """
    )

    parser.add_argument(
        'filepath',
        help='분석할 텍스트 파일 경로'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='상세 통계 정보 출력 (평균 길이, 빈도 분석 등)'
    )

    parser.add_argument(
        '-o', '--output',
        help='결과를 파일로 저장 (지정하지 않으면 화면에 출력)'
    )

    args = parser.parse_args()

    # 파일 존재 여부 확인
    if not Path(args.filepath).exists():
        print(f"❌ 오류: 파일을 찾을 수 없습니다: {args.filepath}")
        sys.exit(1)

    # 파일 읽기
    try:
        with open(args.filepath, 'r', encoding='utf-8') as f:
            text = f.read()
    except UnicodeDecodeError:
        # UTF-8로 읽기 실패 시 다른 인코딩 시도
        try:
            with open(args.filepath, 'r', encoding='cp949') as f:
                text = f.read()
        except Exception as e:
            print(f"❌ 오류: 파일을 읽을 수 없습니다: {e}")
            sys.exit(1)
    except Exception as e:
        print(f"❌ 오류: 파일을 읽을 수 없습니다: {e}")
        sys.exit(1)

    # 텍스트 분석
    stats = analyze_text(text, verbose=args.verbose)

    # 결과 출력 또는 파일 저장
    if args.output:
        # 출력을 파일로 리다이렉트
        import io
        from contextlib import redirect_stdout

        with open(args.output, 'w', encoding='utf-8') as f:
            with redirect_stdout(f):
                print_analysis(stats, Path(args.filepath).name)
        print(f"✅ 분석 결과가 {args.output}에 저장되었습니다.")
    else:
        # 화면에 출력
        print_analysis(stats, Path(args.filepath).name)


if __name__ == "__main__":
    main()