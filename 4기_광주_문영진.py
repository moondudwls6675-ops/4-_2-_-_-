# ---------------
# 종합 실습
# 작성자: 문영진
# 작성일: 2026-07-20
# 작성 목적: 외부 API JSON 데이터를 비동기로 수집하고
# Pydantic으로 검증 후 CSV와 Parquet 형식으로 저장한다.

# 변경 사항:
# -  환경 구성 + 비동기 수집 
# -  스키마 검증 + 저장비교
# -  테스트, 커밋

import asyncio
import time

import httpx
import pandas as pd
from typing import Optional
from pydantic import BaseModel, Field



# ===== Pydantic v2 모델 정의 =====
# API에서 수집한 JSON 데이터를 타입과 범위 기준으로 검증하기 위한 모델

class Weather(BaseModel):
    # 위도 검증
    latitude: float

    # 경도 검증
    longitude: float


class Country(BaseModel):
    # 국가 코드
    cca3: Optional[str] = None

    # 국가 이름
    name: str


class IPInfo(BaseModel):
    # IP 주소
    ip: str

    # 국가 정보
    country: Optional[str] = None

    # 도시 정보
    city: Optional[str] = None

class Todo(BaseModel):
    # 할 일 ID: 0보다 큰 정수만 허용
    id: int = Field(gt=0)

    # 할 일 제목: 최소 1글자 이상
    title: str = Field(min_length=1)

    # 완료 여부: True/False 검증
    completed: bool


# ===== 비동기 API 수집 함수 =====
# httpx AsyncClient를 이용하여 API 요청을 비동기로 처리

async def fetch(client, url):
    # API 요청 실행
    response = await client.get(url)

    # HTTP 오류 발생 시 예외 처리
    response.raise_for_status()

    # JSON 데이터 반환
    return response.json()


# ===== 메인 실행 함수 =====

async def main():

    # 동시에 요청할 3개 API 주소
    urls = [
        "https://api.open-meteo.com/v1/forecast?latitude=37.5665&longitude=126.9780&hourly=temperature_2m,precipitation_probability&forecast_days=3&timezone=Asia/Seoul",
        "https://countries.dev/alpha/KOR",
        "https://ipinfo.io/8.8.8.8/json"
    ]


    # asyncio.gather()를 활용하여 3개 API 동시 수집
    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(
            *(fetch(client, url) for url in urls)
        )


    # ===== Pydantic v2 데이터 검증 =====
    # 수집한 JSON 데이터를 모델에 적용하여 타입 및 범위 검증 수행

    # ===== API 응답 Pydantic 검증 =====
    weather = Weather(**results[0])
    country = Country(**results[1])
    ipinfo= IPInfo(**results[2])


    print("검증 완료")


    # ===== 검증 완료 데이터 DataFrame 변환 =====
    # CSV와 Parquet 저장을 위해 pandas DataFrame 생성

    data = [
        {
        "type": "weather",
        "latitude": weather.latitude,
        "longitude": weather.longitude
    },
    {
        "type": "country",
        "country_name": country.name
    },
    {
        "type": "ip",
        "ip": ipinfo.ip,
        "country": ipinfo.country,
        "city": ipinfo.city
    }
    ]


    df = pd.DataFrame(data)

    print(df)


    # ===== CSV 파일 저장 및 시간 측정 =====

    start = time.time()

    # DataFrame을 CSV 형식으로 저장
    df.to_csv("result.csv", index=False)

    csv_write_time = time.time() - start


    # ===== Parquet 파일 저장 및 시간 측정 =====

    start = time.time()

    # DataFrame을 Parquet 형식으로 저장
    df.to_parquet("result.parquet", index=False)

    parquet_write_time = time.time() - start


    # ===== CSV 파일 읽기 및 시간 측정 =====

    start = time.time()

    pd.read_csv("result.csv")

    csv_read_time = time.time() - start


    # ===== Parquet 파일 읽기 및 시간 측정 =====

    start = time.time()

    pd.read_parquet("result.parquet")

    parquet_read_time = time.time() - start


    # ===== CSV / Parquet 성능 비교 결과 출력 =====

    print("\n===== 시간 비교 =====")

    print(f"CSV 쓰기 시간: {csv_write_time:.6f}초")
    print(f"Parquet 쓰기 시간: {parquet_write_time:.6f}초")

    print(f"CSV 읽기 시간: {csv_read_time:.6f}초")
    print(f"Parquet 읽기 시간: {parquet_read_time:.6f}초")


# 프로그램 실행 시작점
if __name__ == "__main__":
    asyncio.run(main())