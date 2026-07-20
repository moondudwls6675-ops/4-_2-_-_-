"""
============================================================
Practice 1 : 자료구조 집계 · 컴프리헨션 · 제너레이터
작성자 : 문영진
내용 :
1. JSON 파일 읽기
2. amount >= 1000 거래 필터링
3. 지역별 총매출(dict comprehension)
4. Counter 지역별 거래건수
5. defaultdict 카테고리별 amount 리스트
6. Generator 메모리 비교
7. month-category 총매출 집계
8. 상위 3개 거래금액 출력


============================================================
"""

import json
import sys
from collections import Counter, defaultdict


# ----------------------------------------------------------
# JSON 읽기
# ----------------------------------------------------------
def load_json(filename):
    """JSON 파일을 읽어 리스트를 반환한다."""
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)

    except FileNotFoundError:
        print("파일을 찾을 수 없습니다.")
        return []

    except json.JSONDecodeError:
        print("JSON 형식 오류입니다.")
        return []

    except Exception as e:
        print("오류 :", e)
        return []


# ----------------------------------------------------------
# amount >= 1000 필터링
# ----------------------------------------------------------
def filter_sales(sales):
    """1000원 이상 거래만 반환"""
    return [row for row in sales if row["amount"] >= 1000]


# ----------------------------------------------------------
# 지역별 총매출(dict comprehension)
# ----------------------------------------------------------
def region_total(filtered):
    """지역별 총매출 계산"""

    return {
        region: sum(
            row["amount"]
            for row in filtered
            if row["region"] == region
        )
        for region in {row["region"] for row in filtered}
    }


# ----------------------------------------------------------
# Counter
# ----------------------------------------------------------
def region_counter(sales):
    """지역별 거래 건수"""
    return Counter(row["region"] for row in sales)


# ----------------------------------------------------------
# defaultdict
# ----------------------------------------------------------
def category_amounts(sales):
    """카테고리별 amount 리스트"""

    result = defaultdict(list)

    for row in sales:
        result[row["category"]].append(row["amount"])

    return result


# ----------------------------------------------------------
# Generator
# ----------------------------------------------------------
def high_sales_generator(sales):
    """1000원 초과 거래 Generator"""

    for row in sales:
        if row["amount"] > 1000:
            yield row


# ----------------------------------------------------------
# month-category 그룹핑
# ----------------------------------------------------------
def monthly_category_sales(sales):
    """월별 카테고리 총매출"""

    group = defaultdict(lambda: defaultdict(int))

    for row in sales:
        group[row["month"]][row["category"]] += row["amount"]

    return {
        month: dict(category)
        for month, category in group.items()
    }


# ----------------------------------------------------------
# main
# ----------------------------------------------------------
def main():

    sales = load_json("Python_Practice2_Data.json")

    if not sales:
        return

    # 1
    filtered = filter_sales(sales)

    # 2
    region_total_dict = region_total(filtered)

    print("\n지역별 총매출")
    print(region_total_dict)

    # assert (평가기준)
    assert region_total_dict["서울"] == 17670

    # 3
    region_count = region_counter(sales)

    print("\n지역별 거래건수")
    print(region_count)

    print("\nCounter.most_common()")
    print(region_count.most_common())

    # 4
    category_dict = category_amounts(sales)

    print("\n카테고리별 amount")
    print(dict(category_dict))

    # 5
    gen = high_sales_generator(sales)
    lst = [row for row in sales if row["amount"] > 1000]

    print("\n메모리 비교")
    print("Generator :", sys.getsizeof(gen))
    print("List      :", sys.getsizeof(lst))

    assert sys.getsizeof(gen) < sys.getsizeof(lst)

    # 6
    month_sales = monthly_category_sales(sales)

    print("\n월별 카테고리 총매출")
    print(month_sales)

    # 7 (Checkpoint)
    top3 = sorted(
        sales,
        key=lambda x: x["amount"],
        reverse=True
    )[:3]

    print("\nTop3 Amount")

    for row in top3:
        print(row)

    assert top3[0]["amount"] >= top3[1]["amount"] >= top3[2]["amount"]


if __name__ == "__main__":
    main()