#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
과제 6: 암호화 유틸리티
목적: 파일이나 텍스트를 안전하게 보호
"""

import sys
import os
import base64
import hashlib
from pathlib import Path
from getpass import getpass

try:
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
except ImportError:
    print("❌ cryptography 라이브러리가 필요합니다.")
    print("설치: pip install cryptography")
    sys.exit(1)


def generate_key_from_password(password, salt=None):
    """
    비밀번호로부터 암호화 키를 생성합니다.

    Args:
        password (str): 비밀번호
        salt (bytes): 솔트 (None이면 생성)

    Returns:
        tuple: (키, 솔트)
    """
    if salt is None:
        salt = os.urandom(16)

    # PBKDF2HMAC를 사용하여 비밀번호로부터 키 도출
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )

    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return key, salt


def encrypt_data(data, password):
    """
    데이터를 암호화합니다.

    Args:
        data (bytes): 암호화할 데이터
        password (str): 비밀번호

    Returns:
        bytes: 암호화된 데이터 (솔트 포함)
    """
    # 키 생성
    key, salt = generate_key_from_password(password)

    # Fernet 암호화
    fernet = Fernet(key)
    encrypted_data = fernet.encrypt(data)

    # 솔트와 암호화된 데이터를 함께 반환 (솔트는 앞 16바이트)
    return salt + encrypted_data


def decrypt_data(encrypted_data, password):
    """
    데이터를 복호화합니다.

    Args:
        encrypted_data (bytes): 암호화된 데이터 (솔트 포함)
        password (str): 비밀번호

    Returns:
        bytes: 복호화된 데이터

    Raises:
        Exception: 복호화 실패 (잘못된 비밀번호 등)
    """
    # 솔트 추출 (앞 16바이트)
    salt = encrypted_data[:16]
    encrypted_content = encrypted_data[16:]

    # 키 생성
    key, _ = generate_key_from_password(password, salt)

    # Fernet 복호화
    fernet = Fernet(key)
    try:
        decrypted_data = fernet.decrypt(encrypted_content)
        return decrypted_data
    except Exception as e:
        raise Exception("복호화 실패: 비밀번호가 올바르지 않거나 파일이 손상되었습니다.")


def encrypt_file(input_file, output_file, password):
    """
    파일을 암호화합니다.

    Args:
        input_file (str): 입력 파일 경로
        output_file (str): 출력 파일 경로
        password (str): 비밀번호

    Returns:
        int: 암호화된 파일 크기
    """
    # 파일 읽기
    with open(input_file, 'rb') as f:
        data = f.read()

    # 암호화
    encrypted_data = encrypt_data(data, password)

    # 파일 저장
    with open(output_file, 'wb') as f:
        f.write(encrypted_data)

    return len(encrypted_data)


def decrypt_file(input_file, output_file, password):
    """
    파일을 복호화합니다.

    Args:
        input_file (str): 입력 파일 경로 (암호화된 파일)
        output_file (str): 출력 파일 경로
        password (str): 비밀번호

    Returns:
        int: 복호화된 파일 크기
    """
    # 암호화된 파일 읽기
    with open(input_file, 'rb') as f:
        encrypted_data = f.read()

    # 복호화
    decrypted_data = decrypt_data(encrypted_data, password)

    # 파일 저장
    with open(output_file, 'wb') as f:
        f.write(decrypted_data)

    return len(decrypted_data)


def encrypt_batch(directory, pattern, password):
    """
    디렉토리의 여러 파일을 일괄 암호화합니다.

    Args:
        directory (str): 디렉토리 경로
        pattern (str): 파일 패턴 (예: *.txt)
        password (str): 비밀번호

    Returns:
        list: 암호화된 파일 목록
    """
    dir_path = Path(directory)
    files = list(dir_path.glob(pattern))

    encrypted_files = []
    for file_path in files:
        if file_path.suffix != '.enc':  # 이미 암호화된 파일은 제외
            output_file = file_path.parent / f"{file_path.name}.enc"
            try:
                encrypt_file(str(file_path), str(output_file), password)
                encrypted_files.append((str(file_path), str(output_file)))
            except Exception as e:
                print(f"⚠️  {file_path.name} 암호화 실패: {e}")

    return encrypted_files


def main():
    """메인 함수"""
    # 명령줄 인자 확인
    if len(sys.argv) < 3:
        print("사용법: python encryption_tool.py <명령> <파일> [옵션]")
        print("\n명령:")
        print("  encrypt    파일 암호화")
        print("  decrypt    파일 복호화")
        print("  batch      일괄 암호화")
        print("\n옵션:")
        print("  --key <비밀번호>       비밀번호 지정 (지정하지 않으면 입력 프롬프트)")
        print("  --output <파일>        출력 파일명")
        print("  --pattern <패턴>       일괄 처리 시 파일 패턴 (기본: *)")
        print("\n예시:")
        print("  python encryption_tool.py encrypt confidential.txt")
        print("  python encryption_tool.py encrypt confidential.txt --key mypassword")
        print("  python encryption_tool.py decrypt confidential.txt.enc")
        print("  python encryption_tool.py batch ./documents --pattern '*.txt'")
        sys.exit(1)

    command = sys.argv[1].lower()
    target = sys.argv[2]

    # 옵션 파싱
    password = None
    output_file = None
    pattern = '*'

    i = 3
    while i < len(sys.argv):
        if sys.argv[i] == '--key' and i + 1 < len(sys.argv):
            password = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--output' and i + 1 < len(sys.argv):
            output_file = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--pattern' and i + 1 < len(sys.argv):
            pattern = sys.argv[i + 1]
            i += 2
        else:
            i += 1

    # 비밀번호가 지정되지 않은 경우 입력 받기
    if password is None:
        password = getpass("🔑 비밀번호를 입력하세요: ")
        if command == 'encrypt':
            password_confirm = getpass("🔑 비밀번호를 다시 입력하세요: ")
            if password != password_confirm:
                print("❌ 오류: 비밀번호가 일치하지 않습니다.")
                sys.exit(1)

    # 명령 실행
    try:
        if command == 'encrypt':
            # 파일 존재 확인
            if not Path(target).exists():
                print(f"❌ 오류: 파일을 찾을 수 없습니다: {target}")
                sys.exit(1)

            # 출력 파일명 결정
            if output_file is None:
                output_file = f"{target}.enc"

            print(f"\n🔒 암호화 중...")
            print(f"  입력: {target}")
            print(f"  출력: {output_file}")

            # 암호화
            encrypted_size = encrypt_file(target, output_file, password)

            original_size = Path(target).stat().st_size
            print(f"\n✅ 암호화 완료!")
            print(f"  원본 크기: {original_size:,} 바이트")
            print(f"  암호화 크기: {encrypted_size:,} 바이트")
            print(f"  📁 파일: {output_file}\n")

        elif command == 'decrypt':
            # 파일 존재 확인
            if not Path(target).exists():
                print(f"❌ 오류: 파일을 찾을 수 없습니다: {target}")
                sys.exit(1)

            # 출력 파일명 결정
            if output_file is None:
                if target.endswith('.enc'):
                    output_file = target[:-4]  # .enc 제거
                else:
                    output_file = f"{target}.dec"

            print(f"\n🔓 복호화 중...")
            print(f"  입력: {target}")
            print(f"  출력: {output_file}")

            # 복호화
            decrypted_size = decrypt_file(target, output_file, password)

            encrypted_size = Path(target).stat().st_size
            print(f"\n✅ 복호화 완료!")
            print(f"  암호화 크기: {encrypted_size:,} 바이트")
            print(f"  복호화 크기: {decrypted_size:,} 바이트")
            print(f"  📁 파일: {output_file}\n")

        elif command == 'batch':
            # 디렉토리 존재 확인
            if not Path(target).is_dir():
                print(f"❌ 오류: 디렉토리를 찾을 수 없습니다: {target}")
                sys.exit(1)

            print(f"\n🔒 일괄 암호화 중...")
            print(f"  디렉토리: {target}")
            print(f"  패턴: {pattern}")

            # 일괄 암호화
            encrypted_files = encrypt_batch(target, pattern, password)

            print(f"\n✅ 일괄 암호화 완료!")
            print(f"  처리된 파일: {len(encrypted_files)}개\n")

            for original, encrypted in encrypted_files:
                print(f"  ✓ {Path(original).name} → {Path(encrypted).name}")

            print()

        else:
            print(f"❌ 오류: 알 수 없는 명령: {command}")
            print("사용 가능한 명령: encrypt, decrypt, batch")
            sys.exit(1)

    except Exception as e:
        print(f"\n❌ 오류: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
