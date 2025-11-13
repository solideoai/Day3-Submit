#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
과제 9: 리포트 생성기
목적: 데이터를 받아 보기 좋은 보고서 생성
"""

import sys
import json
from pathlib import Path
from datetime import datetime


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Malgun Gothic', '맑은 고딕', 'Apple SD Gothic Neo', sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f7fa;
            padding: 20px;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            border-radius: 8px;
        }}

        .header {{
            text-align: center;
            border-bottom: 3px solid #2c3e50;
            padding-bottom: 20px;
            margin-bottom: 40px;
        }}

        .header h1 {{
            color: #2c3e50;
            font-size: 28px;
            margin-bottom: 10px;
        }}

        .header .meta {{
            color: #7f8c8d;
            font-size: 14px;
        }}

        .summary {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 8px;
            margin-bottom: 40px;
        }}

        .summary h2 {{
            margin-bottom: 20px;
            font-size: 20px;
        }}

        .summary-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
        }}

        .summary-item {{
            background: rgba(255, 255, 255, 0.1);
            padding: 15px;
            border-radius: 6px;
            text-align: center;
        }}

        .summary-item .label {{
            font-size: 14px;
            opacity: 0.9;
            margin-bottom: 5px;
        }}

        .summary-item .value {{
            font-size: 28px;
            font-weight: bold;
        }}

        .section {{
            margin-bottom: 40px;
        }}

        .section h2 {{
            color: #2c3e50;
            border-left: 4px solid #3498db;
            padding-left: 12px;
            margin-bottom: 20px;
            font-size: 20px;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 20px;
        }}

        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ecf0f1;
        }}

        th {{
            background: #34495e;
            color: white;
            font-weight: 600;
        }}

        tr:hover {{
            background: #f8f9fa;
        }}

        .bar-chart {{
            margin: 20px 0;
        }}

        .bar-item {{
            margin-bottom: 15px;
        }}

        .bar-label {{
            display: flex;
            justify-content: space-between;
            margin-bottom: 5px;
            font-size: 14px;
        }}

        .bar-bg {{
            background: #ecf0f1;
            height: 30px;
            border-radius: 4px;
            overflow: hidden;
        }}

        .bar-fill {{
            background: linear-gradient(90deg, #3498db, #2980b9);
            height: 100%;
            display: flex;
            align-items: center;
            padding-left: 10px;
            color: white;
            font-weight: bold;
            font-size: 12px;
            transition: width 0.3s ease;
        }}

        .issues-list, .steps-list {{
            list-style: none;
            padding-left: 0;
        }}

        .issues-list li, .steps-list li {{
            padding: 10px 15px;
            margin-bottom: 8px;
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            border-radius: 4px;
        }}

        .steps-list li {{
            background: #d1ecf1;
            border-left-color: #17a2b8;
        }}

        .footer {{
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ecf0f1;
            color: #7f8c8d;
            font-size: 12px;
        }}

        @media print {{
            body {{
                background: white;
                padding: 0;
            }}
            .container {{
                box-shadow: none;
                padding: 20px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{title}</h1>
            <div class="meta">작성일: {date}</div>
        </div>

        <div class="summary">
            <h2>📊 요약</h2>
            <div class="summary-grid">
                {summary_items}
            </div>
        </div>

        <div class="section">
            <h2>📈 부서별 현황</h2>
            <table>
                <thead>
                    <tr>
                        <th>부서명</th>
                        <th>서비스 수</th>
                        <th>사용자 수</th>
                        <th>만족도</th>
                        <th>예산 집행률 (%)</th>
                    </tr>
                </thead>
                <tbody>
                    {department_rows}
                </tbody>
            </table>
        </div>

        <div class="section">
            <h2>📊 월별 통계</h2>
            <div class="bar-chart">
                {monthly_bars}
            </div>
        </div>

        {issues_section}

        {steps_section}

        <div class="footer">
            <p>본 보고서는 자동으로 생성되었습니다.</p>
            <p>© 2024 정부 디지털 서비스 관리 시스템</p>
        </div>
    </div>
</body>
</html>
"""


def generate_summary_items(summary):
    """요약 항목 HTML 생성"""
    items = []

    mappings = {
        'total_services': ('전체 서비스', '개'),
        'new_services': ('신규 서비스', '개'),
        'improved_services': ('개선 서비스', '개'),
        'user_satisfaction': ('사용자 만족도', '점'),
    }

    for key, (label, unit) in mappings.items():
        value = summary.get(key, 0)
        items.append(f"""
                <div class="summary-item">
                    <div class="label">{label}</div>
                    <div class="value">{value:,}{unit}</div>
                </div>
        """)

    return ''.join(items)


def generate_department_rows(departments):
    """부서별 테이블 행 생성"""
    rows = []

    for dept in departments:
        name = dept.get('name', '')
        services = dept.get('services', 0)
        users = dept.get('users', 0)
        satisfaction = dept.get('satisfaction', 0)
        budget_used = dept.get('budget_used', 0)

        rows.append(f"""
                    <tr>
                        <td>{name}</td>
                        <td>{services:,}개</td>
                        <td>{users:,}명</td>
                        <td>⭐ {satisfaction:.1f}</td>
                        <td>{budget_used:.1f}%</td>
                    </tr>
        """)

    return ''.join(rows)


def generate_monthly_bars(monthly_stats):
    """월별 통계 바 차트 생성"""
    bars = []

    if not monthly_stats:
        return '<p>데이터가 없습니다.</p>'

    max_users = max(stat.get('users', 0) for stat in monthly_stats)

    for stat in monthly_stats:
        month = stat.get('month', '')
        users = stat.get('users', 0)
        services = stat.get('services', 0)

        percentage = (users / max_users * 100) if max_users > 0 else 0

        bars.append(f"""
                <div class="bar-item">
                    <div class="bar-label">
                        <span>{month}</span>
                        <span>사용자: {users:,}명 | 서비스: {services}개</span>
                    </div>
                    <div class="bar-bg">
                        <div class="bar-fill" style="width: {percentage}%">
                            {percentage:.1f}%
                        </div>
                    </div>
                </div>
        """)

    return ''.join(bars)


def generate_issues_section(issues):
    """이슈 섹션 생성"""
    if not issues:
        return ''

    items = ''.join(f'<li>{issue}</li>' for issue in issues)

    return f"""
        <div class="section">
            <h2>⚠️ 주요 이슈</h2>
            <ul class="issues-list">
                {items}
            </ul>
        </div>
    """


def generate_steps_section(steps):
    """향후 계획 섹션 생성"""
    if not steps:
        return ''

    items = ''.join(f'<li>{step}</li>' for step in steps)

    return f"""
        <div class="section">
            <h2>🎯 향후 계획</h2>
            <ul class="steps-list">
                {items}
            </ul>
        </div>
    """


def generate_html_report(data):
    """
    JSON 데이터로부터 HTML 보고서를 생성합니다.

    Args:
        data (dict): 보고서 데이터

    Returns:
        str: HTML 보고서
    """
    title = data.get('title', '보고서')
    date = data.get('date', datetime.now().strftime('%Y-%m-%d'))
    summary = data.get('summary', {})
    departments = data.get('departments', [])
    monthly_stats = data.get('monthly_stats', [])
    issues = data.get('issues', [])
    next_steps = data.get('next_steps', [])

    # HTML 구성
    html = HTML_TEMPLATE.format(
        title=title,
        date=date,
        summary_items=generate_summary_items(summary),
        department_rows=generate_department_rows(departments),
        monthly_bars=generate_monthly_bars(monthly_stats),
        issues_section=generate_issues_section(issues),
        steps_section=generate_steps_section(next_steps),
    )

    return html


def main():
    """메인 함수"""
    # 명령줄 인자 확인
    if len(sys.argv) < 2:
        print("사용법: python report_generator.py <JSON파일> [--output <출력파일>]")
        print("\n옵션:")
        print("  --output <파일>    출력 HTML 파일명")
        print("\n예시:")
        print("  python report_generator.py report_data.json")
        print("  python report_generator.py data.json --output report.html")
        sys.exit(1)

    json_file = sys.argv[1]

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

    # 출력 파일명 결정
    if output_file is None:
        json_path = Path(json_file)
        output_file = json_path.parent / f"{json_path.stem}_report.html"

    print(f"\n📄 HTML 보고서 생성 중...")
    print(f"  입력: {json_file}")

    try:
        # HTML 생성
        html = generate_html_report(data)

        # 파일 저장
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html)

        print(f"\n✅ 보고서 생성 완료!")
        print(f"  출력: {output_file}")
        print(f"  크기: {len(html):,} 바이트")
        print(f"\n💡 웹 브라우저에서 파일을 열어 보고서를 확인하세요.")
        print()

    except Exception as e:
        print(f"\n❌ 오류: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
