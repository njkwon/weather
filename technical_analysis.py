#!/usr/bin/env python3
"""
기술적 분석 지표 계산 모듈
이동평균선, 거래량 등의 기술적 지표를 계산합니다.
"""

import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)


class TechnicalAnalyzer:
    """기술적 분석 클래스"""

    @staticmethod
    def calculate_moving_average(df: pd.DataFrame, period: int, column: str = '종가') -> pd.Series:
        """
        이동평균선을 계산합니다.

        Args:
            df: OHLCV 데이터프레임
            period: 이동평균 기간
            column: 계산할 컬럼명 (기본값: '종가')

        Returns:
            pd.Series: 이동평균값
        """
        if column not in df.columns:
            logger.error(f"컬럼 '{column}'이 데이터프레임에 없습니다.")
            return pd.Series()

        return df[column].rolling(window=period).mean()

    @staticmethod
    def calculate_volume_ma(df: pd.DataFrame, period: int = 20) -> pd.Series:
        """
        거래량 이동평균을 계산합니다.

        Args:
            df: OHLCV 데이터프레임
            period: 이동평균 기간 (기본값: 20일)

        Returns:
            pd.Series: 거래량 이동평균값
        """
        return df['거래량'].rolling(window=period).mean()

    @staticmethod
    def add_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        모든 기술적 지표를 데이터프레임에 추가합니다.

        Args:
            df: OHLCV 데이터프레임

        Returns:
            pd.DataFrame: 지표가 추가된 데이터프레임
        """
        if df.empty:
            return df

        # 복사본 생성
        result = df.copy()

        # 이동평균선 계산
        result['MA5'] = TechnicalAnalyzer.calculate_moving_average(result, 5)
        result['MA20'] = TechnicalAnalyzer.calculate_moving_average(result, 20)
        result['MA50'] = TechnicalAnalyzer.calculate_moving_average(result, 50)

        # 거래량 이동평균
        result['Volume_MA20'] = TechnicalAnalyzer.calculate_volume_ma(result, 20)
        result['Volume_MA50'] = TechnicalAnalyzer.calculate_volume_ma(result, 50)

        # 전일 대비 변화율
        result['일간변화율'] = result['종가'].pct_change() * 100

        # 거래량 비율 (당일 거래량 / 20일 평균 거래량)
        result['거래량비율'] = result['거래량'] / result['Volume_MA20']

        return result

    @staticmethod
    def check_golden_cross(df: pd.DataFrame, short_period: int = 5, long_period: int = 20) -> bool:
        """
        골든크로스 발생 여부를 확인합니다.

        Args:
            df: 기술적 지표가 포함된 데이터프레임
            short_period: 단기 이동평균 기간
            long_period: 장기 이동평균 기간

        Returns:
            bool: 골든크로스 발생 여부
        """
        if df.empty or len(df) < 2:
            return False

        short_col = f'MA{short_period}'
        long_col = f'MA{long_period}'

        if short_col not in df.columns or long_col not in df.columns:
            return False

        # 최근 2일 데이터
        recent = df.tail(2)

        if len(recent) < 2:
            return False

        # 전일: 단기선이 장기선 아래
        # 당일: 단기선이 장기선 위
        prev_short = recent.iloc[-2][short_col]
        prev_long = recent.iloc[-2][long_col]
        curr_short = recent.iloc[-1][short_col]
        curr_long = recent.iloc[-1][long_col]

        # NaN 체크
        if pd.isna([prev_short, prev_long, curr_short, curr_long]).any():
            return False

        return prev_short <= prev_long and curr_short > curr_long

    @staticmethod
    def check_ma_breakout(df: pd.DataFrame, ma_period: int = 50) -> bool:
        """
        이동평균선 돌파 여부를 확인합니다.
        전일대비 4% 이상 상승한 캔들이 MA선을 돌파했는지 확인

        Args:
            df: 기술적 지표가 포함된 데이터프레임
            ma_period: 이동평균 기간 (기본값: 50일)

        Returns:
            bool: 돌파 여부
        """
        if df.empty or len(df) < 2:
            return False

        ma_col = f'MA{ma_period}'

        if ma_col not in df.columns:
            return False

        # 최근 2일 데이터
        recent = df.tail(2)

        if len(recent) < 2:
            return False

        prev_close = recent.iloc[-2]['종가']
        curr_close = recent.iloc[-1]['종가']
        curr_ma = recent.iloc[-1][ma_col]
        prev_ma = recent.iloc[-2][ma_col]

        # NaN 체크
        if pd.isna([prev_close, curr_close, curr_ma, prev_ma]).any():
            return False

        # 전일대비 4% 이상 상승
        change_rate = ((curr_close - prev_close) / prev_close) * 100
        if change_rate < 4:
            return False

        # 전일은 MA선 아래, 당일은 MA선 위 (돌파)
        return prev_close <= prev_ma and curr_close > curr_ma

    @staticmethod
    def get_latest_indicators(df: pd.DataFrame) -> dict:
        """
        최신 기술적 지표 값을 딕셔너리로 반환합니다.

        Args:
            df: 기술적 지표가 포함된 데이터프레임

        Returns:
            dict: 최신 지표 값
        """
        if df.empty:
            return {}

        latest = df.iloc[-1]

        return {
            '종가': latest['종가'],
            '거래량': latest['거래량'],
            'MA5': latest.get('MA5', None),
            'MA20': latest.get('MA20', None),
            'MA50': latest.get('MA50', None),
            '거래량MA20': latest.get('Volume_MA20', None),
            '일간변화율': latest.get('일간변화율', None),
            '거래량비율': latest.get('거래량비율', None)
        }
