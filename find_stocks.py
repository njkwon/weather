#!/usr/bin/env python3
"""
주식 스크리닝 메인 모듈
기획서에 정의된 조건에 따라 종목을 필터링합니다.
"""

import pandas as pd
import logging
from datetime import datetime
from data_collector import StockDataCollector
from technical_analysis import TechnicalAnalyzer

logger = logging.getLogger(__name__)


class StockScreener:
    """주식 스크리닝 클래스"""

    def __init__(self):
        """초기화"""
        self.collector = StockDataCollector()
        self.analyzer = TechnicalAnalyzer()
        self.results = []

    def load_stock_list(self, csv_file: str = "korean_stocks.csv") -> pd.DataFrame:
        """
        종목 리스트를 CSV 파일에서 로드합니다.

        Args:
            csv_file: CSV 파일 경로

        Returns:
            pd.DataFrame: 종목 리스트
        """
        try:
            df = pd.read_csv(csv_file, encoding='utf-8-sig')
            logger.info(f"종목 리스트 로드 완료: {len(df)}개")
            return df
        except FileNotFoundError:
            logger.error(f"파일을 찾을 수 없습니다: {csv_file}")
            logger.info("먼저 'python korean_stocks_downloader.py'를 실행하세요.")
            return pd.DataFrame()

    def check_basic_conditions(self, ticker: str, name: str, market: str) -> dict:
        """
        기본 스크리닝 조건을 확인합니다.

        조건:
        1. 주식가격 5,000원 이상
        2. 전일대비 4% 이상 상승
        3. 거래량 20일 평균의 2배 이상
        4. 전일대비 4% 이상 상승 캔들이 50일선 돌파

        Args:
            ticker: 종목 코드
            name: 종목명
            market: 시장 구분 (KOSPI/KOSDAQ)

        Returns:
            dict: 조건을 만족하는 경우 종목 정보, 그렇지 않으면 None
        """
        try:
            # OHLCV 데이터 수집 (80일)
            df = self.collector.get_ohlcv_data(ticker, days=80)

            if df.empty or len(df) < 50:
                return None

            # 기술적 지표 계산
            df = self.analyzer.add_all_indicators(df)

            # 최근 데이터
            latest = df.iloc[-1]
            prev = df.iloc[-2] if len(df) > 1 else latest

            # 조건 1: 주식가격 5,000원 이상
            if latest['종가'] < 5000:
                return None

            # 조건 2: 전일대비 4% 이상 상승
            price_change_rate = ((latest['종가'] - prev['종가']) / prev['종가']) * 100
            if price_change_rate < 4:
                return None

            # 조건 3: 거래량 20일 평균의 2배 이상
            volume_ma20 = latest.get('Volume_MA20', 0)
            if volume_ma20 == 0 or pd.isna(volume_ma20):
                return None

            volume_ratio = latest['거래량'] / volume_ma20
            if volume_ratio < 2.0:
                return None

            # 조건 4: 50일선 돌파 (4% 이상 상승 캔들)
            ma50_breakout = self.analyzer.check_ma_breakout(df, ma_period=50)
            if not ma50_breakout:
                return None

            # 모든 조건을 만족하는 종목
            return {
                '종목코드': ticker,
                '종목명': name,
                '시장': market,
                '현재가': int(latest['종가']),
                '등락률': round(price_change_rate, 2),
                '거래량': int(latest['거래량']),
                '거래량비율': round(volume_ratio, 2),
                'MA5': round(latest.get('MA5', 0), 0),
                'MA20': round(latest.get('MA20', 0), 0),
                'MA50': round(latest.get('MA50', 0), 0),
                '골든크로스': self.analyzer.check_golden_cross(df, 5, 20),
            }

        except Exception as e:
            logger.debug(f"종목 {ticker}({name}) 분석 중 오류: {e}")
            return None

    def screen_stocks(self, stock_df: pd.DataFrame, max_stocks: int = None) -> list:
        """
        종목 리스트를 스크리닝합니다.

        Args:
            stock_df: 종목 리스트 데이터프레임
            max_stocks: 최대 확인 종목 수 (None이면 전체)

        Returns:
            list: 조건을 만족하는 종목 리스트
        """
        self.results = []

        # 전체 종목 수
        total = len(stock_df) if max_stocks is None else min(max_stocks, len(stock_df))

        logger.info(f"스크리닝 시작: 총 {total}개 종목 분석")

        for idx, row in stock_df.head(total).iterrows():
            ticker = row['ticker']
            name = row['name']
            market = row['market']

            if (idx + 1) % 50 == 0:
                logger.info(f"진행 중... {idx + 1}/{total}")

            # 기본 조건 확인
            result = self.check_basic_conditions(ticker, name, market)

            if result:
                self.results.append(result)
                logger.info(
                    f"발견: {result['종목명']}({result['종목코드']}) - "
                    f"가격: {result['현재가']:,}원, 등락률: {result['등락률']}%, "
                    f"거래량비율: {result['거래량비율']}배"
                )

        logger.info(f"스크리닝 완료: {len(self.results)}개 종목 발견")
        return self.results

    def save_results(self, results: list, output_file: str = None) -> str:
        """
        스크리닝 결과를 CSV 파일로 저장합니다.

        Args:
            results: 스크리닝 결과 리스트
            output_file: 출력 파일명 (None이면 자동 생성)

        Returns:
            str: 저장된 파일명
        """
        if not results:
            logger.warning("저장할 결과가 없습니다.")
            return ""

        # 파일명 생성
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M")
            output_file = f"screening_results_{timestamp}.csv"

        # DataFrame 생성 및 저장
        df = pd.DataFrame(results)
        df.to_csv(output_file, index=False, encoding='utf-8-sig')

        logger.info(f"결과 저장 완료: {output_file}")
        return output_file

    def print_summary(self, results: list):
        """
        스크리닝 결과 요약을 출력합니다.

        Args:
            results: 스크리닝 결과 리스트
        """
        if not results:
            print("\n조건을 만족하는 종목이 없습니다.\n")
            return

        print(f"\n{'='*100}")
        print(f"스크리닝 결과: {len(results)}개 종목")
        print(f"{'='*100}")

        # DataFrame으로 변환
        df = pd.DataFrame(results)

        # 시장별 통계
        print(f"\n[시장별 분포]")
        print(df['시장'].value_counts())

        # 골든크로스 종목
        golden_cross = df[df['골든크로스'] == True]
        if not golden_cross.empty:
            print(f"\n[골든크로스 발생 종목: {len(golden_cross)}개]")
            for _, row in golden_cross.iterrows():
                print(
                    f"  - {row['종목명']}({row['종목코드']}): "
                    f"{row['현재가']:,}원 ({row['등락률']:+.2f}%)"
                )

        # 상위 종목 (등락률 순)
        print(f"\n[등락률 상위 10개 종목]")
        top_10 = df.nlargest(10, '등락률')
        for idx, row in top_10.iterrows():
            print(
                f"  {row['순위'] if '순위' in row else ''} {row['종목명']:10s} "
                f"{row['현재가']:>10,}원  등락률: {row['등락률']:>6.2f}%  "
                f"거래량비율: {row['거래량비율']:>5.2f}배  "
                f"시장: {row['시장']}"
            )

        print(f"{'='*100}\n")


def main():
    """메인 함수"""
    # 로깅 설정
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('stock_screening.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

    # 스크리너 초기화
    screener = StockScreener()

    # 종목 리스트 로드
    stock_df = screener.load_stock_list()
    if stock_df.empty:
        return 1

    # 스크리닝 실행 (테스트: 100개 종목만)
    # 전체 종목 분석 시 max_stocks=None
    results = screener.screen_stocks(stock_df, max_stocks=100)

    # 결과 저장
    if results:
        output_file = screener.save_results(results)
        screener.print_summary(results)
        print(f"\n결과 파일: {output_file}")
    else:
        print("\n조건을 만족하는 종목을 찾지 못했습니다.")

    return 0


if __name__ == "__main__":
    exit(main())
