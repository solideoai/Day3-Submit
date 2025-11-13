#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
과제 5: 로그 분석 시스템
목적: 로그 파일에서 의미있는 정보를 추출
"""

import sys
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict, Counter


class LogEntry:
    """로그 엔트리 클래스"""

    def __init__(self, line):
        """
        로그 라인을 파싱합니다.

        Args:
            line (str): 로그 라인
        """
        self.raw = line
        self.timestamp = None
        self.level = None
        self.ip = None
        self.action = None
        self.details = {}

        self._parse(line)

    def _parse(self, line):
        """로그 라인을 파싱합니다."""
        # 기본 패턴: YYYY-MM-DD HH:MM:SS LEVEL IP ACTION ...
        pattern = r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+(\w+)\s+([\d.]+)\s+(\w+)\s+(.*)'
        match = re.match(pattern, line)

        if match:
            timestamp_str, self.level, self.ip, self.action, details_str = match.groups()

            try:
                self.timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
            except:
                self.timestamp = None

            # 상세 정보 파싱 (key=value 형식)
            detail_pattern = r'(\w+)=(["\']?)([^"\'\s]+)\2'
            for match in re.finditer(detail_pattern, details_str):
                key, _, value = match.groups()
                self.details[key] = value

            # message 파싱 (message="...")
            message_pattern = r'message="([^"]+)"'
            message_match = re.search(message_pattern, details_str)
            if message_match:
                self.details['message'] = message_match.group(1)

    def __repr__(self):
        return f"LogEntry({self.timestamp}, {self.level}, {self.ip}, {self.action})"


def analyze_logs(log_file):
    """
    로그 파일을 분석합니다.

    Args:
        log_file (str): 로그 파일 경로

    Returns:
        dict: 분석 결과
    """
    # 로그 읽기
    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except UnicodeDecodeError:
        with open(log_file, 'r', encoding='cp949') as f:
            lines = f.readlines()

    entries = []
    for line in lines:
        line = line.strip()
        if line:
            entry = LogEntry(line)
            if entry.level:  # 유효한 엔트리만 추가
                entries.append(entry)

    if not entries:
        return None

    # 통계 수집
    stats = {
        'total_logs': len(entries),
        'level_counts': Counter(),
        'hourly_distribution': defaultdict(int),
        'ip_counts': Counter(),
        'action_counts': Counter(),
        'user_counts': Counter(),
        'errors': [],
        'warnings': [],
        'critical_events': [],
        'security_issues': [],
    }

    for entry in entries:
        # 레벨별 집계
        stats['level_counts'][entry.level] += 1

        # 시간대별 집계
        if entry.timestamp:
            hour = entry.timestamp.hour
            stats['hourly_distribution'][hour] += 1

        # IP별 집계
        if entry.ip:
            stats['ip_counts'][entry.ip] += 1

        # 액션별 집계
        if entry.action:
            stats['action_counts'][entry.action] += 1

        # 사용자별 집계
        if 'user' in entry.details:
            stats['user_counts'][entry.details['user']] += 1

        # 에러 수집
        if entry.level == 'ERROR':
            stats['errors'].append({
                'timestamp': entry.timestamp,
                'ip': entry.ip,
                'action': entry.action,
                'details': entry.details,
                'raw': entry.raw
            })

        # 경고 수집
        if entry.level == 'WARNING':
            stats['warnings'].append({
                'timestamp': entry.timestamp,
                'ip': entry.ip,
                'action': entry.action,
                'details': entry.details,
                'raw': entry.raw
            })

        # 크리티컬 이벤트 수집
        if entry.level == 'CRITICAL':
            stats['critical_events'].append({
                'timestamp': entry.timestamp,
                'ip': entry.ip,
                'action': entry.action,
                'details': entry.details,
                'raw': entry.raw
            })

        # 보안 이슈 탐지
        if entry.action == 'LOGIN':
            if entry.details.get('status') == 'FAILED':
                stats['security_issues'].append({
                    'type': 'LOGIN_FAILED',
                    'timestamp': entry.timestamp,
                    'ip': entry.ip,
                    'user': entry.details.get('user', 'unknown')
                })
            elif entry.details.get('status') == 'BLOCKED':
                stats['security_issues'].append({
                    'type': 'ACCOUNT_BLOCKED',
                    'timestamp': entry.timestamp,
                    'ip': entry.ip,
                    'user': entry.details.get('user', 'unknown'),
                    'reason': entry.details.get('reason', '')
                })

        if entry.action == 'ACCESS':
            if entry.details.get('status') in ['401', '403']:
                stats['security_issues'].append({
                    'type': 'UNAUTHORIZED_ACCESS',
                    'timestamp': entry.timestamp,
                    'ip': entry.ip,
                    'resource': entry.details.get('resource', ''),
                    'status': entry.details.get('status')
                })

    return stats


def print_analysis_report(stats, log_file):
    """
    분석 결과를 출력합니다.

    Args:
        stats (dict): 분석 통계
        log_file (str): 로그 파일명
    """
    print("\n" + "=" * 80)
    print(f"📊 로그 분석 보고서")
    print("=" * 80)
    print(f"파일: {log_file}")
    print(f"총 로그 수: {stats['total_logs']:,}개")
    print("=" * 80)

    # 레벨별 통계
    print("\n📈 로그 레벨별 통계")
    print("-" * 80)
    for level in ['INFO', 'WARNING', 'ERROR', 'CRITICAL']:
        count = stats['level_counts'].get(level, 0)
        percentage = (count / stats['total_logs'] * 100) if stats['total_logs'] > 0 else 0
        bar = '█' * (count * 40 // stats['total_logs']) if stats['total_logs'] > 0 else ''
        print(f"  {level:10} : {count:5}개 ({percentage:5.1f}%) {bar}")

    # 시간대별 분포
    if stats['hourly_distribution']:
        print("\n⏰ 시간대별 분포")
        print("-" * 80)
        sorted_hours = sorted(stats['hourly_distribution'].items())
        max_count = max(stats['hourly_distribution'].values()) if stats['hourly_distribution'] else 1

        for hour, count in sorted_hours:
            bar = '█' * (count * 40 // max_count)
            print(f"  {hour:02d}:00 : {count:5}개 {bar}")

    # IP 주소별 Top 5
    if stats['ip_counts']:
        print("\n🌐 IP 주소별 접근 (Top 5)")
        print("-" * 80)
        for ip, count in stats['ip_counts'].most_common(5):
            print(f"  {ip:20} : {count:5}회")

    # 액션별 통계
    if stats['action_counts']:
        print("\n🎯 액션별 통계")
        print("-" * 80)
        for action, count in stats['action_counts'].most_common():
            percentage = (count / stats['total_logs'] * 100) if stats['total_logs'] > 0 else 0
            print(f"  {action:15} : {count:5}회 ({percentage:5.1f}%)")

    # 사용자별 통계
    if stats['user_counts']:
        print("\n👤 사용자별 활동")
        print("-" * 80)
        for user, count in stats['user_counts'].most_common():
            print(f"  {user:20} : {count:5}회")

    # 보안 이슈
    if stats['security_issues']:
        print("\n🚨 보안 이슈")
        print("-" * 80)
        print(f"  총 {len(stats['security_issues'])}건의 보안 이슈 탐지\n")

        # 보안 이슈 타입별 집계
        issue_types = Counter(issue['type'] for issue in stats['security_issues'])
        for issue_type, count in issue_types.items():
            print(f"  {issue_type:25} : {count}건")

        print("\n  상세 내역:")
        for i, issue in enumerate(stats['security_issues'][:10], 1):  # 최대 10개만 표시
            timestamp = issue['timestamp'].strftime('%Y-%m-%d %H:%M:%S') if issue['timestamp'] else 'N/A'
            if issue['type'] == 'LOGIN_FAILED':
                print(f"    {i}. [{timestamp}] {issue['ip']} - 로그인 실패 (사용자: {issue['user']})")
            elif issue['type'] == 'ACCOUNT_BLOCKED':
                print(f"    {i}. [{timestamp}] {issue['ip']} - 계정 차단 (사용자: {issue['user']}, 사유: {issue.get('reason', '')})")
            elif issue['type'] == 'UNAUTHORIZED_ACCESS':
                print(f"    {i}. [{timestamp}] {issue['ip']} - 비인가 접근 (리소스: {issue['resource']}, 상태: {issue['status']})")

        if len(stats['security_issues']) > 10:
            print(f"    ... 외 {len(stats['security_issues']) - 10}건")

    # 에러 상세
    if stats['errors']:
        print("\n❌ 에러 상세")
        print("-" * 80)
        print(f"  총 {len(stats['errors'])}건의 에러\n")

        for i, error in enumerate(stats['errors'][:5], 1):  # 최대 5개만 표시
            timestamp = error['timestamp'].strftime('%Y-%m-%d %H:%M:%S') if error['timestamp'] else 'N/A'
            print(f"  {i}. [{timestamp}] {error['ip']} - {error['action']}")
            if error['details']:
                for key, value in error['details'].items():
                    print(f"     {key}: {value}")
            print()

        if len(stats['errors']) > 5:
            print(f"  ... 외 {len(stats['errors']) - 5}건")

    # 크리티컬 이벤트
    if stats['critical_events']:
        print("\n🔥 크리티컬 이벤트")
        print("-" * 80)
        print(f"  총 {len(stats['critical_events'])}건의 크리티컬 이벤트\n")

        for i, event in enumerate(stats['critical_events'], 1):
            timestamp = event['timestamp'].strftime('%Y-%m-%d %H:%M:%S') if event['timestamp'] else 'N/A'
            print(f"  {i}. [{timestamp}] {event['ip']} - {event['action']}")
            if 'message' in event['details']:
                print(f"     메시지: {event['details']['message']}")
            print()

    # 경고 요약
    if stats['warnings']:
        print("\n⚠️  경고 요약")
        print("-" * 80)
        print(f"  총 {len(stats['warnings'])}건의 경고")

    print("\n" + "=" * 80 + "\n")


def main():
    """메인 함수"""
    # 명령줄 인자 확인
    if len(sys.argv) < 2:
        print("사용법: python log_analyzer.py <로그파일>")
        print("\n예시:")
        print("  python log_analyzer.py system_access.log")
        sys.exit(1)

    log_file = sys.argv[1]

    # 파일 존재 여부 확인
    if not Path(log_file).exists():
        print(f"❌ 오류: 파일을 찾을 수 없습니다: {log_file}")
        sys.exit(1)

    # 로그 분석
    try:
        stats = analyze_logs(log_file)

        if stats is None:
            print("❌ 오류: 유효한 로그 엔트리를 찾을 수 없습니다.")
            sys.exit(1)

        # 결과 출력
        print_analysis_report(stats, Path(log_file).name)

    except Exception as e:
        print(f"❌ 오류: 로그 분석 중 문제가 발생했습니다: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
