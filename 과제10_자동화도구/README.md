# 과제 10: 자동화 도구

## 목표
반복적인 파일 작업을 자동으로 처리하는 프로그램 개발

## 요구사항
- 날짜별 백업
- 파일 정리 규칙 적용
- 설정 파일 기반 동작

## 파일 구조
```
과제10_자동화도구/
├── README.md
├── automation_config.json       # 자동화 설정 파일
├── automation_tool.py           # 메인 프로그램 (작성 필요)
└── project_files/               # 테스트용 샘플 파일들
    ├── documents/
    ├── data/
    ├── logs/
    └── config/
```

## 실행 방법
```bash
python automation_tool.py --config automation_config.json
```

## 체크포인트
- [ ] 설정 파일을 읽어 처리하는가?
- [ ] 안전한 백업이 이루어지는가?
- [ ] 로그를 남기는가?
