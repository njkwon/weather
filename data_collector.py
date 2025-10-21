#!/usr/bin/env python3
"""
주식 데이터 수집 모듈
pykrx를 사용하여 OHLCV 데이터를 수집합니다.
"""

import pandas as pd
from pykrx import stock
from datetime import datetime, timedelta
import logging
import time

logger = logging.getLogger(__name__)


class StockDataCollector:
    """주식 데이터 수집 클래스"""

    def __init__(self):
        """초기화"""
        self.data_cache = {}

    def get_ohlcv_data(self, ticker: str, days: int = 80) -> pd.DataFrame:
        """
        특정 종목의 OHLCV 데이터를 가져옵니다.

        Args:
            ticker: 종목 코드 (예: '005930')
            days: 가져올 일수 (기본값: 80일)

        Returns:
            pd.DataFrame: OHLCV 데이터 (컬럼: 날짜, 시가, 고가, 저가, 종가, 거래량)
        """
        # 캐시 확인
        cache_key = f"{ticker}_{days}"
        if cache_key in self.data_cache:
            return self.data_cache[cache_key]

        try:
            # 날짜 범위 계산
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days + 30)  # 공휴일 등을 고려해 여유있게

            end_str = end_date.strftime("%Y%m%d")
            start_str = start_date.strftime("%Y%m%d")

            # OHLCV 데이터 가져오기
            df = stock.get_market_ohlcv(start_str, end_str, ticker)

            if df is None or df.empty:
                logger.warning(f"종목 {ticker}의 데이터를 가져올 수 없습니다.")
                return pd.DataFrame()

            # 인덱스 리셋 (날짜를 컬럼으로)
            df = df.reset_index()
            df.columns = ['날짜', '시가', '고가', '저가', '종가', '거래량']

            # 최근 days 개의 데이터만 유지
            df = df.tail(days)

            # 캐시에 저장
            self.data_cache[cache_key] = df

            return df

        except Exception as e:
            logger.error(f"종목 {ticker} 데이터 수집 중 오류: {e}")
            return pd.DataFrame()

    def get_current_price(self, ticker: str) -> dict:
        """
        종목의 현재가 정보를 가져옵니다.

        Args:
            ticker: 종목 코드

        Returns:
            dict: 현재가 정보 (종가, 전일대비, 등락률, 거래량 등)
        """
        try:
            today = datetime.now().strftime("%Y%m%d")

            # 오늘 데이터 가져오기
            df = stock.get_market_ohlcv(today, today, ticker)

            if df is None or df.empty:
                # 오늘 데이터가 없으면 최근 데이터 사용
                yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")
                df = stock.get_market_ohlcv(yesterday, yesterday, ticker)

            if df is None or df.empty:
                return {}

            # 최근 종가
            latest = df.iloc[-1]

            # 전일 종가 (등락률 계산용)
            prev_date = (datetime.now() - timedelta(days=2)).strftime("%Y%m%d")
            prev_df = stock.get_market_ohlcv(prev_date, prev_date, ticker)

            prev_close = prev_df.iloc[-1]['종가'] if not prev_df.empty else latest['종가']

            # 등락률 계산
            change = latest['종가'] - prev_close
            change_rate = (change / prev_close * 100) if prev_close > 0 else 0

            return {
                '종가': latest['종가'],
                '시가': latest['시가'],
                '고가': latest['고가'],
                '저가': latest['저가'],
                '거래량': latest['거래량'],
                '전일대비': change,
                '등락률': change_rate
            }

        except Exception as e:
            logger.error(f"종목 {ticker} 현재가 조회 중 오류: {e}")
            return {}

    def get_bulk_ohlcv(self, tickers: list, days: int = 80, delay: float = 0.1) -> dict:
        """
        여러 종목의 OHLCV 데이터를 일괄 수집합니다.

        Args:
            tickers: 종목 코드 리스트
            days: 가져올 일수
            delay: API 호출 간 대기 시간 (초)

        Returns:
            dict: {ticker: DataFrame} 형태의 딕셔너리
        """
        result = {}

        total = len(tickers)
        for idx, ticker in enumerate(tickers, 1):
            logger.info(f"데이터 수집 중... ({idx}/{total}) - {ticker}")

            df = self.get_ohlcv_data(ticker, days)
            if not df.empty:
                result[ticker] = df

            # API 부하 방지를 위한 딜레이
            if idx < total:
                time.sleep(delay)

        return result

    def clear_cache(self):
        """캐시 초기화"""
        self.data_cache.clear()
        logger.info("데이터 캐시 초기화 완료")
