#!/usr/bin/env python3
"""
Perplexity AI 연동 모듈
Perplexity API를 사용하여 종목에 대한 심층 리서치를 수행합니다.
"""

import os
import logging
from typing import Dict, Optional
import requests
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

logger = logging.getLogger(__name__)


class PerplexityResearcher:
    """Perplexity AI를 활용한 종목 리서치 클래스"""

    def __init__(self, api_key: Optional[str] = None):
        """
        초기화

        Args:
            api_key: Perplexity API 키 (None이면 환경 변수에서 로드)
        """
        self.api_key = api_key or os.getenv("PERPLEXITY_API_KEY")
        self.api_url = "https://api.perplexity.ai/chat/completions"
        self.model = "llama-3.1-sonar-small-128k-online"  # 온라인 검색 가능 모델

        if not self.api_key:
            logger.warning("PERPLEXITY_API_KEY가 설정되지 않았습니다.")
            logger.warning(".env 파일을 생성하거나 환경 변수를 설정하세요.")

    def _call_api(self, messages: list, max_tokens: int = 2000) -> Optional[str]:
        """
        Perplexity API를 호출합니다.

        Args:
            messages: 대화 메시지 리스트
            max_tokens: 최대 토큰 수

        Returns:
            str: API 응답 텍스트
        """
        if not self.api_key:
            logger.error("API 키가 없습니다.")
            return None

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": self.model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": 0.2,
                "top_p": 0.9,
                "stream": False
            }

            response = requests.post(self.api_url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()

            result = response.json()
            return result['choices'][0]['message']['content']

        except requests.exceptions.RequestException as e:
            logger.error(f"API 호출 중 오류: {e}")
            return None
        except (KeyError, IndexError) as e:
            logger.error(f"응답 파싱 중 오류: {e}")
            return None

    def research_company_overview(self, ticker: str, name: str) -> Optional[str]:
        """
        기업 개요를 조사합니다.

        Args:
            ticker: 종목 코드
            name: 종목명

        Returns:
            str: 기업 개요 (사업 영역, 주요 제품/서비스)
        """
        messages = [
            {
                "role": "system",
                "content": "당신은 한국 주식시장 전문 애널리스트입니다. 정확하고 간결하게 답변하세요."
            },
            {
                "role": "user",
                "content": f"{name}({ticker}) 기업에 대해 다음 정보를 간략히 요약해주세요:\n"
                          f"1. 주요 사업 영역\n"
                          f"2. 대표 제품/서비스\n"
                          f"3. 시장 내 포지션\n\n"
                          f"각 항목을 3-4줄 이내로 작성해주세요."
            }
        ]

        return self._call_api(messages)

    def research_recent_news(self, ticker: str, name: str) -> Optional[str]:
        """
        최근 뉴스 및 공시를 조사합니다.

        Args:
            ticker: 종목 코드
            name: 종목명

        Returns:
            str: 최근 뉴스 요약 및 호재/악재 분석
        """
        messages = [
            {
                "role": "system",
                "content": "당신은 한국 주식시장 전문 애널리스트입니다. 최신 정보를 바탕으로 정확하게 분석하세요."
            },
            {
                "role": "user",
                "content": f"{name}({ticker})의 최근 1개월 뉴스와 공시를 분석하여 다음을 요약해주세요:\n"
                          f"1. 주요 뉴스 (3개 이내)\n"
                          f"2. 중요 공시 내용\n"
                          f"3. 호재/악재 평가\n\n"
                          f"각 항목을 간결하게 작성하고, 정보가 없다면 '정보 없음'으로 표시하세요."
            }
        ]

        return self._call_api(messages)

    def research_financials(self, ticker: str, name: str) -> Optional[str]:
        """
        재무 정보를 조사합니다.

        Args:
            ticker: 종목 코드
            name: 종목명

        Returns:
            str: 재무 상태 요약
        """
        messages = [
            {
                "role": "system",
                "content": "당신은 재무 분석 전문가입니다. 핵심 지표를 중심으로 분석하세요."
            },
            {
                "role": "user",
                "content": f"{name}({ticker})의 최근 재무 상태를 분석해주세요:\n"
                          f"1. 최근 분기 실적 (매출, 영업이익)\n"
                          f"2. 전년 동기 대비 성장률\n"
                          f"3. 재무 건전성 평가\n\n"
                          f"각 항목을 간결하게 작성하세요."
            }
        ]

        return self._call_api(messages)

    def research_major_shareholders(self, ticker: str, name: str) -> Optional[str]:
        """
        대주주 및 지분 정보를 조사합니다.

        Args:
            ticker: 종목 코드
            name: 종목명

        Returns:
            str: 주요 주주 정보
        """
        messages = [
            {
                "role": "system",
                "content": "당신은 기업 지배구조 분석 전문가입니다."
            },
            {
                "role": "user",
                "content": f"{name}({ticker})의 주요 주주 구조를 조사해주세요:\n"
                          f"1. 최대주주 및 지분율\n"
                          f"2. 주요 주주 (상위 3-5인)\n"
                          f"3. 최근 지분 변동 사항\n\n"
                          f"간결하게 요약해주세요."
            }
        ]

        return self._call_api(messages)

    def research_investment_points(self, ticker: str, name: str) -> Optional[str]:
        """
        투자 포인트를 분석합니다.

        Args:
            ticker: 종목 코드
            name: 종목명

        Returns:
            str: SWOT 분석 및 투자 논리
        """
        messages = [
            {
                "role": "system",
                "content": "당신은 투자 전문가입니다. 객관적이고 균형잡힌 시각으로 분석하세요."
            },
            {
                "role": "user",
                "content": f"{name}({ticker})에 대한 투자 분석을 제공해주세요:\n"
                          f"1. 강점 (Strengths)\n"
                          f"2. 약점 (Weaknesses)\n"
                          f"3. 기회 (Opportunities)\n"
                          f"4. 위협 (Threats)\n"
                          f"5. 핵심 투자 포인트\n\n"
                          f"각 항목을 2-3개 핵심 사항만 간결하게 작성하세요."
            }
        ]

        return self._call_api(messages)

    def generate_full_report(self, ticker: str, name: str, price_info: Dict) -> Dict[str, str]:
        """
        종목에 대한 전체 리포트를 생성합니다.

        Args:
            ticker: 종목 코드
            name: 종목명
            price_info: 가격 정보 딕셔너리

        Returns:
            dict: 각 섹션별 리서치 결과
        """
        logger.info(f"{name}({ticker})에 대한 Perplexity AI 리서치 시작...")

        report = {
            "종목코드": ticker,
            "종목명": name,
            "현재가": price_info.get("현재가", "N/A"),
            "등락률": price_info.get("등락률", "N/A"),
        }

        # 각 섹션별 리서치 (API 키가 있을 때만)
        if self.api_key:
            sections = [
                ("기업개요", self.research_company_overview),
                ("최근뉴스", self.research_recent_news),
                ("재무정보", self.research_financials),
                ("주요주주", self.research_major_shareholders),
                ("투자포인트", self.research_investment_points),
            ]

            for section_name, research_func in sections:
                logger.info(f"  - {section_name} 조사 중...")
                result = research_func(ticker, name)
                report[section_name] = result if result else "정보를 가져올 수 없습니다."
        else:
            report["참고"] = "Perplexity API 키가 설정되지 않아 AI 리서치를 수행할 수 없습니다."

        logger.info(f"{name}({ticker}) 리서치 완료")
        return report


def main():
    """테스트용 메인 함수"""
    logging.basicConfig(level=logging.INFO)

    # 테스트
    researcher = PerplexityResearcher()

    # 삼성전자 예시
    test_info = {
        "현재가": 70000,
        "등락률": 5.2
    }

    report = researcher.generate_full_report("005930", "삼성전자", test_info)

    print("\n" + "="*80)
    print("Perplexity AI 리서치 결과")
    print("="*80)
    for key, value in report.items():
        print(f"\n[{key}]")
        print(value)
    print("="*80)


if __name__ == "__main__":
    main()
