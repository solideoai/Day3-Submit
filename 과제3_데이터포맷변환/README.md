# 과제 3: 데이터 포맷 변환기

## 목표
서로 다른 데이터 형식 간 변환이 가능한 프로그램 개발

## 요구사항
- CSV to JSON, JSON to CSV 양방향 지원
- 한글 인코딩 처리
- 중첩된 구조 지원

## 파일 구조
```
과제3_데이터포맷변환/
├── README.md
├── government_data.csv          # 샘플 CSV 파일
└── format_converter.py          # 메인 프로그램 (작성 필요)
```

## 실행 방법
```bash
# CSV to JSON
python format_converter.py government_data.csv --to json

# JSON to CSV
python format_converter.py data.json --to csv
```

## 체크포인트
- [ ] 인코딩 문제를 해결했는가?
- [ ] 데이터 무결성이 유지되는가?
- [ ] 변환 후 원본과 동일한 정보를 담고 있는가?
