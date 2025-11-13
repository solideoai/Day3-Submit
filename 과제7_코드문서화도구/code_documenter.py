#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
과제 7: 코드 문서화 도구
목적: 기존 코드에 설명을 자동으로 추가
"""

import sys
import ast
import re
from pathlib import Path
from datetime import datetime


def analyze_function(func_node):
    """
    함수 노드를 분석하여 정보를 추출합니다.

    Args:
        func_node (ast.FunctionDef): 함수 AST 노드

    Returns:
        dict: 함수 정보 (이름, 매개변수, 반환 여부 등)
    """
    info = {
        'name': func_node.name,
        'params': [],
        'has_return': False,
        'existing_docstring': ast.get_docstring(func_node),
        'lineno': func_node.lineno,
    }

    # 매개변수 분석
    for arg in func_node.args.args:
        param_info = {
            'name': arg.arg,
            'annotation': ast.unparse(arg.annotation) if arg.annotation else None
        }
        info['params'].append(param_info)

    # return 문 존재 여부 확인
    for node in ast.walk(func_node):
        if isinstance(node, ast.Return) and node.value is not None:
            info['has_return'] = True
            break

    return info


def generate_docstring(func_info):
    """
    함수 정보로부터 docstring을 생성합니다.

    Args:
        func_info (dict): 함수 정보

    Returns:
        str: 생성된 docstring
    """
    lines = []

    # 함수 설명 (함수명 기반으로 간단한 설명 생성)
    func_name = func_info['name']
    description = generate_description(func_name)
    lines.append(f'    """{description}')

    # 매개변수 섹션
    if func_info['params']:
        lines.append('')
        lines.append('    Args:')
        for param in func_info['params']:
            param_type = param['annotation'] if param['annotation'] else 'type'
            lines.append(f"        {param['name']} ({param_type}): {param['name']} 설명")

    # 반환값 섹션
    if func_info['has_return']:
        lines.append('')
        lines.append('    Returns:')
        lines.append('        type: 반환값 설명')

    lines.append('    """')

    return '\n'.join(lines)


def generate_description(func_name):
    """
    함수명으로부터 설명을 생성합니다.

    Args:
        func_name (str): 함수명

    Returns:
        str: 생성된 설명
    """
    # 함수명 패턴 매칭
    patterns = {
        r'^validate': '데이터의 유효성을 검증합니다.',
        r'^check': '조건을 확인합니다.',
        r'^get': '값을 가져옵니다.',
        r'^set': '값을 설정합니다.',
        r'^calculate': '값을 계산합니다.',
        r'^create': '새로운 객체를 생성합니다.',
        r'^delete': '객체를 삭제합니다.',
        r'^update': '객체를 업데이트합니다.',
        r'^find': '객체를 찾습니다.',
        r'^parse': '데이터를 파싱합니다.',
        r'^format': '데이터를 포맷팅합니다.',
        r'^convert': '데이터를 변환합니다.',
        r'^analyze': '데이터를 분석합니다.',
        r'^process': '데이터를 처리합니다.',
        r'^generate': '데이터를 생성합니다.',
        r'^mask': '데이터를 마스킹합니다.',
    }

    for pattern, description in patterns.items():
        if re.match(pattern, func_name, re.IGNORECASE):
            return description

    # 기본 설명
    # snake_case를 읽기 쉽게 변환
    words = func_name.split('_')
    if len(words) > 1:
        return f"{' '.join(words)} 기능을 수행합니다."

    return "함수 기능을 수행합니다."


def add_docstrings_to_code(source_code):
    """
    소스 코드에 docstring을 추가합니다.

    Args:
        source_code (str): 원본 소스 코드

    Returns:
        tuple: (문서화된 코드, 통계)
    """
    try:
        tree = ast.parse(source_code)
    except SyntaxError as e:
        raise Exception(f"코드 파싱 오류: {e}")

    # 함수 찾기
    functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]

    if not functions:
        return source_code, {'total': 0, 'added': 0, 'existing': 0}

    # 각 함수 분석
    func_infos = []
    for func in functions:
        info = analyze_function(func)
        func_infos.append(info)

    # 소스 코드 줄 단위로 분할
    lines = source_code.split('\n')

    # 역순으로 처리 (줄 번호가 변하지 않도록)
    stats = {'total': len(func_infos), 'added': 0, 'existing': 0}

    for info in reversed(func_infos):
        if info['existing_docstring']:
            stats['existing'] += 1
            continue

        # docstring 생성
        docstring = generate_docstring(info)

        # 함수 정의 다음 줄에 삽입
        insert_line = info['lineno']  # 함수 정의 줄 (1-based)

        # 들여쓰기 확인
        func_line = lines[insert_line - 1]
        indent = len(func_line) - len(func_line.lstrip())

        # docstring 삽입
        docstring_lines = docstring.split('\n')
        for i, doc_line in enumerate(reversed(docstring_lines)):
            lines.insert(insert_line, doc_line)

        stats['added'] += 1

    return '\n'.join(lines), stats


def document_file(input_file, output_file=None):
    """
    Python 파일에 docstring을 추가합니다.

    Args:
        input_file (str): 입력 파일 경로
        output_file (str): 출력 파일 경로 (None이면 자동 생성)

    Returns:
        tuple: (출력 파일 경로, 통계)
    """
    # 파일 읽기
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            source_code = f.read()
    except UnicodeDecodeError:
        with open(input_file, 'r', encoding='cp949') as f:
            source_code = f.read()

    # docstring 추가
    documented_code, stats = add_docstrings_to_code(source_code)

    # 출력 파일명 결정
    if output_file is None:
        input_path = Path(input_file)
        output_file = input_path.parent / f"{input_path.stem}_documented{input_path.suffix}"

    # 파일 저장
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(documented_code)

    return output_file, stats


def main():
    """메인 함수"""
    # 명령줄 인자 확인
    if len(sys.argv) < 2:
        print("사용법: python code_documenter.py <Python파일> [--output <출력파일>]")
        print("\n옵션:")
        print("  --output <파일>    출력 파일명 (지정하지 않으면 _documented 접미사)")
        print("\n예시:")
        print("  python code_documenter.py undocumented_code.py")
        print("  python code_documenter.py code.py --output documented_code.py")
        sys.exit(1)

    input_file = sys.argv[1]

    # 옵션 파싱
    output_file = None
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--output' and i + 1 < len(sys.argv):
            output_file = sys.argv[i + 1]
            i += 2
        else:
            i += 1

    # 파일 존재 확인
    if not Path(input_file).exists():
        print(f"❌ 오류: 파일을 찾을 수 없습니다: {input_file}")
        sys.exit(1)

    # 파일 확장자 확인
    if not input_file.endswith('.py'):
        print(f"⚠️  경고: Python 파일(.py)이 아닙니다: {input_file}")

    print(f"\n📝 코드 문서화 중...")
    print(f"  입력: {input_file}")

    try:
        # 문서화 실행
        result_file, stats = document_file(input_file, output_file)

        print(f"\n✅ 문서화 완료!")
        print(f"  출력: {result_file}")
        print(f"\n📊 통계:")
        print(f"  총 함수 수: {stats['total']}개")
        print(f"  문서 추가: {stats['added']}개")
        print(f"  기존 문서: {stats['existing']}개")

        if stats['added'] > 0:
            print(f"\n💡 {stats['added']}개 함수에 docstring이 추가되었습니다.")
            print(f"   필요에 따라 생성된 docstring을 수정하세요.")

        print()

    except Exception as e:
        print(f"\n❌ 오류: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
