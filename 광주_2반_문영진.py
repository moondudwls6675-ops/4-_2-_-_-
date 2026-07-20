# ---------------
# Practice 2 - 파일 I/O, 예외 처리, Pydantic 검증 실습
# 작성자: 문영진
# 작성일: 2026-07-20
# 작성 목적: JSON 판매 데이터를 검증하고 CSV와 JSON으로 저장한다.
# 
# 변경 사항:
# -  Python_Practice2_Data.json 파일을 읽도록 수정했다.
# -  SalesRecord 모델로 데이터 형식을 검증한다.
# -  정상 데이터와 오류 데이터를 valid와 errors로 분리한다.
# - 정상 결과는 valid.csv, 오류 결과는 errors.json으로 저장한다.
# - valid.csv를 다시 읽어 저장된 데이터 건수를 확인한다.


import csv
import json
import logging
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field, ValidationError


BASE_DIR = Path(__file__).parent
INPUT_FILE = BASE_DIR.parent / "Python_Practice2_Data.json"
VALID_FILE = BASE_DIR / "valid.csv"
ERROR_FILE = BASE_DIR / "errors.json"

logger = logging.getLogger('pipeline')


# JSON 파일을 읽어 dict 리스트로 반환
def safe_load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        logger.error(f"파일을 찾을 수 없습니다: {path}")
        return None
    except json.JSONDecodeError:
        logger.error(f"JSON 형식이 올바르지 않습니다: {path}")
        return None


# CSV 파일을 읽어 dict 리스트로 반환
def safe_load_csv(path):
    try:
        with open(path, "r", encoding="utf-8-sig", newline="") as file:
            rows = list(csv.DictReader(file))
    except FileNotFoundError:
        logger.error(f"파일을 찾을 수 없습니다: {path}")
        return None
    else:
        logger.info(f"{path.name} 파일에서 {len(rows)}건을 읽었습니다.")
        return rows
    finally:
        print("로딩 종료")


# 판매 데이터의 입력 조건을 정의
class SalesRecord(BaseModel):
    month: str = Field(min_length=1)
    region: str = Field(min_length=1)
    amount: float = Field(gt=0)
    category: Optional[str] = None


# 데이터를 검증하여 정상 목록과 오류 목록으로 분리
def validate_sales(raw_data):
    valid = []
    errors = []

    for row_number, row in enumerate(raw_data, start=1):
        try:
            valid.append(SalesRecord(**row))
        except ValidationError as error:
            print(f"{row_number}번째 데이터 검증 오류")
            print(error)
            errors.append({"row": row_number, "error": str(error)})

    return valid, errors


# 정상 데이터는 CSV로, 오류 데이터는 JSON으로 저장
def save_results(valid, errors):
    fieldnames = ["month", "region", "amount", "category"]

    with open(VALID_FILE, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(record.model_dump() for record in valid)

    with open(ERROR_FILE, "w", encoding="utf-8") as file:
        json.dump(errors, file, ensure_ascii=False)


def main():
    # 없는 CSV 파일을 읽으면 None이 반환되는지 확인
    missing_data = safe_load_csv(BASE_DIR / "없는파일.csv")
    assert missing_data is None

    raw_data = safe_load_json(INPUT_FILE)
    if raw_data is None:
        return

    valid, errors = validate_sales(raw_data)
    print(f"검증 성공: {len(valid)}건")
    print(f"검증 실패: {len(errors)}건")

    # 모든 입력 데이터가 valid 또는 errors에 포함되었는지 확인
    assert len(valid) + len(errors) == len(raw_data)

    save_results(valid, errors)

    reloaded = safe_load_csv(VALID_FILE)
    assert reloaded is not None
    assert len(reloaded) == len(valid)


if __name__ == "__main__":
    main()