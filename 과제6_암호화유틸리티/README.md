# 과제 6: 암호화 유틸리티

## 목표
파일이나 텍스트를 안전하게 보호하는 프로그램 개발

## 요구사항
- 양방향 암호화 지원
- 안전한 키 관리
- 배치 처리 지원

## 파일 구조
```
과제6_암호화유틸리티/
├── README.md
├── confidential.txt             # 샘플 기밀 문서
└── encryption_tool.py           # 메인 프로그램 (작성 필요)
```

## 실행 방법
```bash
# 암호화
python encryption_tool.py encrypt confidential.txt --key mykey

# 복호화
python encryption_tool.py decrypt confidential.txt.enc --key mykey
```

## 체크포인트
- [ ] 암호화가 안전한가?
- [ ] 키 관리가 적절한가?
- [ ] 사용자 친화적인가?
