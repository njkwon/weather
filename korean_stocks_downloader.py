#!/usr/bin/env python3
"""
한국 주식 종목 리스트 다운로더
KOSPI 및 KOSDAQ 상장 종목 정보를 pykrx를 통해 수집합니다.
"""

import pandas as pd
from pykrx import stock
from datetime import datetime
import logging

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def download_korean_stocks() -> pd.DataFrame:
    """
    KOSPI 및 KOSDAQ 상장 종목 리스트를 다운로드합니다.

    Returns:
        pd.DataFrame: 종목 코드, 종목명, 시장 구분이 포함된 데이터프레임
    """
    logger.info("한국 주식 종목 리스트 다운로드 시작")

    try:
        # 오늘 날짜
        today = datetime.now().strftime("%Y%m%d")

        # KOSPI 종목 리스트
        logger.info("KOSPI 종목 수집 중...")
        kospi_tickers = stock.get_market_ticker_list(today, market="KOSPI")
        kospi_data = []
        for ticker in kospi_tickers:
            name = stock.get_market_ticker_name(ticker)
            kospi_data.append({
                'ticker': ticker,
                'name': name,
                'market': 'KOSPI'
            })
        logger.info(f"KOSPI 종목 {len(kospi_data)}개 수집 완료")

        # KOSDAQ 종목 리스트
        logger.info("KOSDAQ 종목 수집 중...")
        kosdaq_tickers = stock.get_market_ticker_list(today, market="KOSDAQ")
        kosdaq_data = []
        for ticker in kosdaq_tickers:
            name = stock.get_market_ticker_name(ticker)
            kosdaq_data.append({
                'ticker': ticker,
                'name': name,
                'market': 'KOSDAQ'
            })
        logger.info(f"KOSDAQ 종목 {len(kosdaq_data)}개 수집 완료")

        # 데이터프레임 생성
        df = pd.DataFrame(kospi_data + kosdaq_data)

        # CSV 파일로 저장
        output_file = "korean_stocks.csv"
        df.to_csv(output_file, index=False, encoding='utf-8-sig')
        logger.info(f"총 {len(df)}개 종목 정보를 {output_file}에 저장 완료")

        return df

    except Exception as e:
        logger.error(f"종목 리스트 다운로드 중 오류 발생: {e}")
        raise


def main():
    """메인 함수"""
    try:
        df = download_korean_stocks()
        print(f"\n{'='*60}")
        print(f"종목 리스트 다운로드 완료!")
        print(f"{'='*60}")
        print(f"KOSPI: {len(df[df['market']=='KOSPI'])}개")
        print(f"KOSDAQ: {len(df[df['market']=='KOSDAQ'])}개")
        print(f"총계: {len(df)}개")
        print(f"{'='*60}\n")

    except Exception as e:
        logger.error(f"프로그램 실행 중 오류: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
