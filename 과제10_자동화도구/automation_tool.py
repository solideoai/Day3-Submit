#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
과제 10: 자동화 도구
목적: 반복적인 파일 작업을 자동으로 처리
"""

import sys
import os
import json
import shutil
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
import fnmatch


def load_config(config_file):
    """
    설정 파일을 로드합니다.

    Args:
        config_file (str): 설정 파일 경로

    Returns:
        dict: 설정 데이터
    """
    with open(config_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_file_hash(filepath):
    """
    파일의 MD5 해시를 계산합니다.

    Args:
        filepath (str): 파일 경로

    Returns:
        str: MD5 해시
    """
    hash_md5 = hashlib.md5()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def should_exclude(filepath, exclude_patterns):
    """
    파일이 제외 패턴에 해당하는지 확인합니다.

    Args:
        filepath (Path): 파일 경로
        exclude_patterns (list): 제외 패턴 목록

    Returns:
        bool: 제외 여부
    """
    for pattern in exclude_patterns:
        if fnmatch.fnmatch(filepath.name, pattern):
            return True
    return False


def backup_files(config, base_dir):
    """
    파일을 백업합니다.

    Args:
        config (dict): 백업 설정
        base_dir (Path): 기준 디렉토리

    Returns:
        dict: 백업 통계
    """
    folders = config.get('folders', [])
    exclude_patterns = config.get('exclude_patterns', [])
    compression = config.get('compression', False)

    # 백업 디렉토리 생성
    backup_dir = base_dir / 'backups' / datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_dir.mkdir(parents=True, exist_ok=True)

    stats = {
        'total_files': 0,
        'total_size': 0,
        'excluded_files': 0,
        'backed_up_files': 0
    }

    for folder in folders:
        folder_path = base_dir / folder

        if not folder_path.exists():
            print(f"  ⚠️  폴더를 찾을 수 없습니다: {folder}")
            continue

        # 폴더 내 모든 파일 탐색
        for file_path in folder_path.rglob('*'):
            if file_path.is_file():
                stats['total_files'] += 1

                # 제외 패턴 확인
                if should_exclude(file_path, exclude_patterns):
                    stats['excluded_files'] += 1
                    continue

                # 백업 대상
                relative_path = file_path.relative_to(base_dir)
                backup_path = backup_dir / relative_path

                # 백업 디렉토리 생성
                backup_path.parent.mkdir(parents=True, exist_ok=True)

                # 파일 복사
                shutil.copy2(file_path, backup_path)

                stats['backed_up_files'] += 1
                stats['total_size'] += file_path.stat().st_size

    # 압축 (선택사항)
    if compression and stats['backed_up_files'] > 0:
        print(f"  📦 백업 압축 중...")
        archive_name = backup_dir.parent / f"{backup_dir.name}"
        shutil.make_archive(str(archive_name), 'zip', backup_dir)
        shutil.rmtree(backup_dir)
        stats['archive'] = f"{archive_name}.zip"

    return stats, backup_dir


def organize_files(config, base_dir):
    """
    파일을 정리합니다.

    Args:
        config (dict): 정리 설정
        base_dir (Path): 기준 디렉토리

    Returns:
        dict: 정리 통계
    """
    rules = config.get('rules', [])

    stats = {
        'total_moved': 0,
        'total_errors': 0
    }

    for rule in rules:
        pattern = rule.get('pattern', '*')
        destination = rule.get('destination', '')
        older_than_days = rule.get('older_than_days', 0)
        create_year_folders = rule.get('create_year_folders', False)

        # 패턴에 맞는 파일 찾기
        for file_path in base_dir.rglob(pattern):
            if not file_path.is_file():
                continue

            # 날짜 조건 확인
            if older_than_days > 0:
                file_age = datetime.now() - datetime.fromtimestamp(file_path.stat().st_mtime)
                if file_age.days < older_than_days:
                    continue

            # 대상 경로 결정
            dest_path = base_dir / destination

            # 연도 폴더 생성
            if create_year_folders:
                file_year = datetime.fromtimestamp(file_path.stat().st_mtime).year
                dest_path = dest_path / str(file_year)

            dest_path.mkdir(parents=True, exist_ok=True)

            # 파일 이동
            try:
                dest_file = dest_path / file_path.name

                # 같은 이름의 파일이 있으면 번호 추가
                counter = 1
                while dest_file.exists():
                    stem = file_path.stem
                    suffix = file_path.suffix
                    dest_file = dest_path / f"{stem}_{counter}{suffix}"
                    counter += 1

                shutil.move(str(file_path), str(dest_file))
                stats['total_moved'] += 1

            except Exception as e:
                print(f"  ❌ 파일 이동 실패: {file_path.name} - {e}")
                stats['total_errors'] += 1

    return stats


def cleanup_files(config, base_dir):
    """
    파일을 정리합니다.

    Args:
        config (dict): 정리 설정
        base_dir (Path): 기준 디렉토리

    Returns:
        dict: 정리 통계
    """
    delete_empty_folders = config.get('delete_empty_folders', False)
    remove_duplicates = config.get('remove_duplicates', False)
    max_file_age_days = config.get('max_file_age_days', 0)

    stats = {
        'deleted_folders': 0,
        'deleted_duplicates': 0,
        'deleted_old_files': 0
    }

    # 중복 파일 제거
    if remove_duplicates:
        file_hashes = {}

        for file_path in base_dir.rglob('*'):
            if file_path.is_file():
                file_hash = get_file_hash(file_path)

                if file_hash in file_hashes:
                    # 중복 파일 삭제
                    file_path.unlink()
                    stats['deleted_duplicates'] += 1
                else:
                    file_hashes[file_hash] = file_path

    # 오래된 파일 삭제
    if max_file_age_days > 0:
        cutoff_date = datetime.now() - timedelta(days=max_file_age_days)

        for file_path in base_dir.rglob('*'):
            if file_path.is_file():
                file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)

                if file_mtime < cutoff_date:
                    file_path.unlink()
                    stats['deleted_old_files'] += 1

    # 빈 폴더 삭제
    if delete_empty_folders:
        for dir_path in sorted(base_dir.rglob('*'), reverse=True):
            if dir_path.is_dir() and not any(dir_path.iterdir()):
                dir_path.rmdir()
                stats['deleted_folders'] += 1

    return stats


def main():
    """메인 함수"""
    # 명령줄 인자 확인
    if len(sys.argv) < 2:
        print("사용법: python automation_tool.py [--config <설정파일>] [--dir <기준디렉토리>]")
        print("\n옵션:")
        print("  --config <파일>    설정 파일 경로 (기본: automation_config.json)")
        print("  --dir <디렉토리>   기준 디렉토리 (기본: project_files)")
        print("  --backup-only      백업만 수행")
        print("  --organize-only    정리만 수행")
        print("  --cleanup-only     정리만 수행")
        print("\n예시:")
        print("  python automation_tool.py --config automation_config.json")
        print("  python automation_tool.py --dir ./project_files --backup-only")
        sys.exit(1)

    # 옵션 파싱
    config_file = 'automation_config.json'
    base_directory = 'project_files'
    backup_only = False
    organize_only = False
    cleanup_only = False

    i = 1
    while i < len(sys.argv):
        if sys.argv[i] == '--config' and i + 1 < len(sys.argv):
            config_file = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--dir' and i + 1 < len(sys.argv):
            base_directory = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--backup-only':
            backup_only = True
            i += 1
        elif sys.argv[i] == '--organize-only':
            organize_only = True
            i += 1
        elif sys.argv[i] == '--cleanup-only':
            cleanup_only = True
            i += 1
        else:
            i += 1

    # 설정 파일 확인
    if not Path(config_file).exists():
        print(f"❌ 오류: 설정 파일을 찾을 수 없습니다: {config_file}")
        sys.exit(1)

    # 기준 디렉토리 확인
    base_dir = Path(base_directory)
    if not base_dir.exists():
        print(f"❌ 오류: 디렉토리를 찾을 수 없습니다: {base_directory}")
        sys.exit(1)

    print(f"\n🤖 자동화 도구 실행")
    print(f"=" * 70)
    print(f"설정 파일: {config_file}")
    print(f"기준 디렉토리: {base_directory}")
    print(f"=" * 70)

    try:
        # 설정 로드
        config = load_config(config_file)

        # 백업
        if not organize_only and not cleanup_only:
            print(f"\n💾 백업 시작...")
            backup_config = config.get('backup_rules', {})
            backup_stats, backup_dir = backup_files(backup_config, base_dir)

            print(f"\n✅ 백업 완료!")
            print(f"  총 파일: {backup_stats['total_files']}개")
            print(f"  백업됨: {backup_stats['backed_up_files']}개")
            print(f"  제외됨: {backup_stats['excluded_files']}개")
            print(f"  총 크기: {backup_stats['total_size']:,} 바이트")

            if 'archive' in backup_stats:
                print(f"  압축 파일: {backup_stats['archive']}")
            else:
                print(f"  백업 위치: {backup_dir}")

        # 파일 정리
        if not backup_only and not cleanup_only:
            print(f"\n📁 파일 정리 시작...")
            organize_config = config.get('file_organization', {})
            organize_stats = organize_files(organize_config, base_dir)

            print(f"\n✅ 파일 정리 완료!")
            print(f"  이동된 파일: {organize_stats['total_moved']}개")

            if organize_stats['total_errors'] > 0:
                print(f"  오류: {organize_stats['total_errors']}개")

        # 정리
        if not backup_only and not organize_only:
            print(f"\n🧹 정리 시작...")
            cleanup_config = config.get('cleanup', {})
            cleanup_stats = cleanup_files(cleanup_config, base_dir)

            print(f"\n✅ 정리 완료!")
            print(f"  삭제된 중복 파일: {cleanup_stats['deleted_duplicates']}개")
            print(f"  삭제된 오래된 파일: {cleanup_stats['deleted_old_files']}개")
            print(f"  삭제된 빈 폴더: {cleanup_stats['deleted_folders']}개")

        print(f"\n{'=' * 70}")
        print(f"✅ 모든 작업이 완료되었습니다!")
        print(f"{'=' * 70}\n")

    except Exception as e:
        print(f"\n❌ 오류: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
