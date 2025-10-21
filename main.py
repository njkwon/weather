#!/usr/bin/env python3
"""
한국 주식 스크리닝 시스템 - 메인 프로그램
기술적 분석 + Perplexity AI 리서치 통합 시스템
"""

import logging
import sys
from datetime import datetime
from find_stocks import StockScreener
from perplexity_research import PerplexityResearcher


def setup_logging():
    """로깅 설정"""
    log_format = '%(asctime)s - %(levelname)s - %(message)s'
    log_file = f'stock_screening_{datetime.now().strftime("%Y%m%d")}.log'

    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )


def print_menu():
    """메뉴 출력"""
    print("\n" + "="*80)
    print(" 한국 주식 스크리닝 시스템".center(80))
    print("="*80)
    print("\n[메뉴]")
    print("  1. 기본 스크리닝 (빠른 검색)")
    print("  2. AI 리서치 포함 스크리닝 (Perplexity AI)")
    print("  3. 특정 종목 상세 분석")
    print("  4. 종목 리스트 업데이트")
    print("  0. 종료")
    print("="*80)


def basic_screening(max_stocks=None):
    """
    기본 스크리닝 실행

    Args:
        max_stocks: 최대 분석 종목 수 (None이면 전체)
    """
    print("\n[기본 스크리닝 시작]")

    screener = StockScreener()

    # 종목 리스트 로드
    stock_df = screener.load_stock_list()
    if stock_df.empty:
        print("종목 리스트를 불러올 수 없습니다.")
        print("먼저 메뉴 4번으로 종목 리스트를 업데이트하세요.")
        return

    # 스크리닝 실행
    results = screener.screen_stocks(stock_df, max_stocks=max_stocks)

    # 결과 출력 및 저장
    if results:
        output_file = screener.save_results(results)
        screener.print_summary(results)
        print(f"\n결과 파일: {output_file}")
    else:
        print("\n조건을 만족하는 종목을 찾지 못했습니다.")


def ai_research_screening(max_stocks=None, max_research=5):
    """
    AI 리서치 포함 스크리닝 실행

    Args:
        max_stocks: 최대 분석 종목 수
        max_research: AI 리서치할 최대 종목 수
    """
    print("\n[AI 리서치 포함 스크리닝 시작]")

    # 기본 스크리닝 먼저 실행
    screener = StockScreener()
    stock_df = screener.load_stock_list()

    if stock_df.empty:
        print("종목 리스트를 불러올 수 없습니다.")
        return

    results = screener.screen_stocks(stock_df, max_stocks=max_stocks)

    if not results:
        print("\n조건을 만족하는 종목을 찾지 못했습니다.")
        return

    # 결과 요약 출력
    screener.print_summary(results)

    # Perplexity AI 리서치
    print(f"\n[상위 {max_research}개 종목 AI 리서치 시작]")
    researcher = PerplexityResearcher()

    # 등락률 기준 상위 종목 선택
    sorted_results = sorted(results, key=lambda x: x['등락률'], reverse=True)
    top_stocks = sorted_results[:max_research]

    ai_reports = []
    for idx, stock in enumerate(top_stocks, 1):
        print(f"\n{idx}/{max_research}: {stock['종목명']}({stock['종목코드']}) 리서치 중...")

        price_info = {
            "현재가": stock["현재가"],
            "등락률": stock["등락률"]
        }

        report = researcher.generate_full_report(
            stock["종목코드"],
            stock["종목명"],
            price_info
        )
        ai_reports.append(report)

        # 리포트 출력
        print_ai_report(report)

    # 전체 결과 저장
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    output_file = f"screening_results_with_ai_{timestamp}.csv"
    screener.save_results(results, output_file)

    print(f"\n전체 결과 저장: {output_file}")


def analyze_specific_stock():
    """특정 종목 상세 분석"""
    print("\n[특정 종목 상세 분석]")

    ticker = input("종목 코드를 입력하세요 (예: 005930): ").strip()
    name = input("종목명을 입력하세요 (예: 삼성전자): ").strip()

    if not ticker or not name:
        print("종목 코드와 종목명을 모두 입력해야 합니다.")
        return

    # 기술적 분석
    from data_collector import StockDataCollector
    from technical_analysis import TechnicalAnalyzer

    collector = StockDataCollector()
    analyzer = TechnicalAnalyzer()

    print(f"\n{name}({ticker}) 데이터 수집 중...")
    df = collector.get_ohlcv_data(ticker, days=80)

    if df.empty:
        print("데이터를 가져올 수 없습니다.")
        return

    # 기술적 지표 계산
    df = analyzer.add_all_indicators(df)
    latest_indicators = analyzer.get_latest_indicators(df)

    # 기술적 분석 결과 출력
    print("\n" + "="*80)
    print(f" {name}({ticker}) 기술적 분석".center(80))
    print("="*80)
    print(f"\n현재가: {latest_indicators.get('종가', 0):,.0f}원")
    print(f"일간변화율: {latest_indicators.get('일간변화율', 0):+.2f}%")
    print(f"거래량: {latest_indicators.get('거래량', 0):,}주")
    print(f"거래량비율: {latest_indicators.get('거래량비율', 0):.2f}배")
    print(f"\n이동평균선:")
    print(f"  MA5:  {latest_indicators.get('MA5', 0):,.0f}원")
    print(f"  MA20: {latest_indicators.get('MA20', 0):,.0f}원")
    print(f"  MA50: {latest_indicators.get('MA50', 0):,.0f}원")

    golden_cross = analyzer.check_golden_cross(df, 5, 20)
    ma50_breakout = analyzer.check_ma_breakout(df, 50)

    print(f"\n패턴 분석:")
    print(f"  골든크로스 (MA5/MA20): {'발생' if golden_cross else '미발생'}")
    print(f"  MA50 돌파: {'발생' if ma50_breakout else '미발생'}")

    # Perplexity AI 리서치
    do_ai = input("\nPerplexity AI 리서치를 진행하시겠습니까? (y/n): ").strip().lower()

    if do_ai == 'y':
        researcher = PerplexityResearcher()
        price_info = {
            "현재가": latest_indicators.get('종가', 0),
            "등락률": latest_indicators.get('일간변화율', 0)
        }

        report = researcher.generate_full_report(ticker, name, price_info)
        print_ai_report(report)


def print_ai_report(report: dict):
    """AI 리포트 출력"""
    print("\n" + "="*80)
    print(f" {report['종목명']}({report['종목코드']}) AI 리서치 리포트".center(80))
    print("="*80)

    for key, value in report.items():
        if key not in ['종목코드', '종목명', '현재가', '등락률']:
            print(f"\n[{key}]")
            print(value)
            print("-"*80)


def update_stock_list():
    """종목 리스트 업데이트"""
    print("\n[종목 리스트 업데이트]")

    from korean_stocks_downloader import download_korean_stocks

    try:
        df = download_korean_stocks()
        print(f"\n업데이트 완료!")
        print(f"KOSPI: {len(df[df['market']=='KOSPI'])}개")
        print(f"KOSDAQ: {len(df[df['market']=='KOSDAQ'])}개")
        print(f"총계: {len(df)}개")
    except Exception as e:
        print(f"업데이트 중 오류 발생: {e}")


def main():
    """메인 함수"""
    setup_logging()

    print("\n한국 주식 스크리닝 시스템을 시작합니다...")

    while True:
        print_menu()
        choice = input("\n선택 (0-4): ").strip()

        if choice == '0':
            print("\n프로그램을 종료합니다.")
            break

        elif choice == '1':
            # 기본 스크리닝
            max_input = input("최대 분석 종목 수 (전체 분석: Enter): ").strip()
            max_stocks = int(max_input) if max_input else None
            basic_screening(max_stocks=max_stocks)

        elif choice == '2':
            # AI 리서치 포함 스크리닝
            max_input = input("최대 분석 종목 수 (기본: 100): ").strip()
            max_stocks = int(max_input) if max_input else 100

            research_input = input("AI 리서치할 상위 종목 수 (기본: 5): ").strip()
            max_research = int(research_input) if research_input else 5

            ai_research_screening(max_stocks=max_stocks, max_research=max_research)

        elif choice == '3':
            # 특정 종목 분석
            analyze_specific_stock()

        elif choice == '4':
            # 종목 리스트 업데이트
            update_stock_list()

        else:
            print("잘못된 선택입니다. 다시 선택해주세요.")

        input("\n계속하려면 Enter를 누르세요...")

    return 0


if __name__ == "__main__":
    try:
        exit(main())
    except KeyboardInterrupt:
        print("\n\n사용자에 의해 프로그램이 종료되었습니다.")
        exit(0)
    except Exception as e:
        logging.error(f"예기치 않은 오류 발생: {e}", exc_info=True)
        exit(1)
