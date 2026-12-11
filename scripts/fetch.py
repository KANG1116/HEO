#!/usr/bin/env python3
"""
우동 자동 수집 스크립트 v0.15 (핵심: 동네 소식 자동 보기)

시범 1곳 + RSS 확인된 8곳 + 목록 HTML 파싱 확인된 13곳, 총 22개 지역을 돈다.
(성동구는 data.json에 따로 있다.)
  - 서울 성동구: data.json (기존 동작 그대로 유지 — 이 서버에서 직접
    가져오면 연결이 끊겨, 실패 시 브라우저로 확인한 기존 소식을 유지한다)
  - RSS 8곳: 강남구, 서초구, 노원구, 구로구, 금천구(보도자료), 대구광역시,
    군위군, 도봉구 동 게시판(방학1동 위주, 본청 공지 아님)
    -> data_nationwide.json (2026-11-18 서버 직접 가져오기 + 브라우저로 확인됨)
  - 목록 HTML 파싱 13곳: 경기 하남시·가평군·군포시·양주시·파주시·이천시·김포시,
    서울 송파구·영등포구·종로구·마포구, 세종특별자치시, 대전 동구
    -> data_nationwide.json (2026-11-18 서버 직접 가져오기 + 브라우저로 확인됨)
  - 구미시는 제외: RSS 주소로 열면 구미시청 HTML 포털이 나오고 RSS 항목이
    없다. 브라우저(2026-11-18 14:07 KST)와 서버 직접 가져오기 둘 다 확인했다.
  - 이번 단계에서 제외(목록 파싱 미확인): 연천군(직접 가져오기 끊김,
    browser.open도 실패), 안성시(목록은 파싱되나 상세 링크가 POST 방식이라
    GET으로 미검증), 용산구(직접 가져오기 끊김, 스냅샷 66일 전),
    중구(직접 가져오기 끊김, 개별 글 cid가 목록에 노출되지 않음).
    정부24 지자체 소식은 보조용으로만 본다(지역 필터 srchArea 확인됨,
    원문보기는 각 지자체 홈페이지로 감. 공고·고시 위주라 주 경로 아님).
  - 동 행정복지센터 (v0.6, 2026-11-19 확인): 성동구 17개 동 '우리동 소식'
    게시판(selectBbsNttList.do 계열, v0.5 파서 재사용)과 송파구 27개 동
    (게시판 1개 bbsNo=36·key=2619 공유, 동 이름 카테고리 필터) -> data_dong.json.
    송파구는 26개가 아니라 27개 동이다(위례동 포함. 잠실1동·잠실5동은 없음).
    성동구는 이 서버에서 직접 가져오기가 끊겨 브라우저 경유가 필요하다.
    동 소식은 주민등록 공시송달·최고공고 비중이 높아 선별이 필요할 수 있다.
    동별 레지스트리는 sources_dong.yaml에도 기록돼 있다.
  - 동 행정복지센터 (v0.8, 2026-11-19 확인): 13개 구 238개 동 -> data_dong.json.
    관악구 21개 동(게시판 1개 cbIdx=366 공유, deptCode 필터), 강동구 19개 동
    (동별 서브사이트 새소식), 광진구 15개 동(동별 게시판 B0000127, 1~3페이지 합산),
    동대문구 15개 동(게시판 1개 bbsNo=72 공유, 동 카테고리 필터),
    동작구 15개 동(동별 게시판 B0000301, 1~3페이지 합산),
    서대문구 14개 동(동별 시민게시판, EUC-KR),
    성북구 20개 동(게시판 1개 bbsNo=90 공유, 동 카테고리 필터),
    양천구 18개 동(동별 게시판 cbIdx, 1~2페이지 합산),
    은평구 16개 동(게시판 1개 bbsNo=43 공유, 동 카테고리 필터, ep.go.kr www 없음).
    제외: 강북구(동 게시판 B0000199 확인, 목록 URL 미검증, gangbuk.go.kr:18000 직접
    가져오기 타임아웃), 강서구(동 게시판 목록 URL 미확인), 중랑구(동 게시판 목록 URL
    미확인, jungnang.go.kr 연결 실패). 제외 사유는 sources_dong.yaml excluded에 기록.
    카테고리는 기존 classify() 그대로 공사·교통 글을 'work'로 묶는다.
  - 동 행정복지센터 (v0.9, 2026-11-19 확인): 20개 구 343개 동 -> data_dong.json.
    서초구 18개 동(동별 DongList cbIdx=57 + dongCode), 영등포구 18개 동
    (동별 게시판 bbsNo·key, parse_bbs_list 재사용), 마포구 16개 동
    (동별 서브사이트 우리동네소식), 도봉구 14개 동(동별 bbs.asp?code),
    강북구 13개 동(동별 게시판 B0000199, menuNo·dongCd, gangbuk.go.kr:18000),
    구로구 16개 동(게시판 1개 bbsNo=794 공유, 동 카테고리 필터),
    금천구 10개 동(게시판 bbsNo=4 + 부서코드 필터).
    강북구는 이 서버 urllib로는 :18000 포트가 프록시에서 막혀(403) fetch가
    실패할 수 있고, 그 경우 기존 소식을 유지한다(curl로는 200 확인).
    제외: 종로구·중구·용산구·강서구·중랑구(동 게시판 목록 URL 미확인).
  - 동 행정복지센터 (v0.10, 2026-11-20 확인): 21개 구 358개 동 -> data_dong.json.
    중구 15개 동(동별 CMS 게시판 content.do?cmsid, parse_junggu_dong_list 신규).
    중구는 이 서버 직접 가져오기가 끊겨 브라우저 경유로 채웠다(150개).
    목록 텍스트에 개별 글 cid가 노출되지 않아 원문 링크는 목록 URL이다.
    종로구·중랑구는 목록 URL 확인됐으나 라이브 소식 채우기가 대기 중이다
    (종로구: 통합 게시판 1개 + 담당부서 구분, bbsId BBSMSTR_000000000911;
    중랑구: 동별 우리동소식 B0000262, menuNo 규칙 확인).
    두 구 파서 초안은 work/*/parser_note.md에만 있고, 실측 HTML 검증 전에는
    fetch.py 동 수집 루프에 연결하지 않는다. 제외: 용산구·강서구(목록 URL 미확인).
  - 동 행정복지센터 (v0.11, 2026-11-21 확인): 22개 구 374개 동 -> data_dong.json.
    중랑구 16개 동(동별 우리동소식 B0000262, parse_jungnang 신규).
    옛 호스트 dong.jungnang.seoul.kr는 죽었고(DNS 조회 불가),
    사이트가 https://www.jungnang.go.kr/dong/… 로 이전됐다.
    menuNo는 실측값이다(500011+(code-1)*100 규칙이 아님 — 면목제2동은 500111이
    아니라 500110, 이후 동도 500210/500310… 식으로 10 단위). 최신 글 등록일에
    2026-11-20이 있어 라이브 확인됐다. 이 서버 직접 가져오기는 빈 응답으로
    차단돼(curl 52 Empty reply, https/http 모두) 브라우저 경유로 채운다.
    _merge_keep_old 키도 고쳤다: list-kind는 (url, title, date)로 판정한다.
    detail-kind는 URL 기준 그대로다. 단, 제목+날짜까지 같은 실제 다른 글
    2쌍(면목제4동 2026-08-20, 망우본동 2026-11-03)은 1건씩으로 합쳐져
    중랑구 총 160건 중 158건이 된다(감수 — 번호 구분은 파서 추가 작업 필요).
    제외: 용산구·강서구(목록 URL 미확인), 종로구(라이브 채우기 대기).
  - 동 행정복지센터 (v0.12, 2026-11-23 확인): 24개 구 411개 동 -> data_dong.json.
    총 4,074건(402개 동 3,963건 + 종로구 9개 동 90건 + 강서구 화곡1·4동
    채움 18건 + 노원구 새 글 3건). 종로구 17개 동 170건, 강서구 20개 동
    200건 완성. 2026-11-23 12:44 전체 실행으로 검증됨.
    강서구 20개 동(동별 gs 코드 목록, parse_gangseo 신규 초안).
    목록 URL: https://www.gangseo.seoul.kr/<gs_code>?srchStdg=<stdg>.
  - 동 행정복지센터 (v0.13, 2026-12-10 확인): 인천·경기 87개 동 -> data_dong.json.
  - 동 행정복지센터 (v0.14, 2026-12-10 확인): 수원 장안구 10개 동·팔달구 10개 동
    -> data_dong.json. 미추홀구 21개 동은 사이트 복구 시 재수집.
  - 동 행정복지센터 (v0.15, 2026-12-10 확인): 인천·경기 178개 동 추가 — 고양시
    덕양구 21·일산동구 12·일산서구 11(통합 보드 q_bbsCode=1071 + q_clCode),
    화성시 16(통합 보드 q_bbsCode=1048 + q_deptCode), 안산시 상록구 13·단원구 12
    (동별 보드 bbs_code D0001~D0025), 평택시 17(bcIdx=41 + 동별 mid),
    부천시 원미구 20·소사구 10·오정구 7(basicboard + boardtypeid·menuid),
    인천 연수구 15(.asp dongnews.asp + dong_idx), 제물포구 18(JSP notice.jsp,
    연안동만 bbsMsgList.do), 영종구 6(pst/list.do + dong_sn) -> 45개 구 696개 동.
    미추홀구 21개 동은 사이트 복구 시 재수집.
    2026-12-03 저녁 라이브 검증 보고서(work/live_verify_20261203.md,
    work/yongin/yongin_giheung_suji_live_20261203.md) 기준. 서울 24개 구
    411개 동에 더해 수원 권선구 12개 동(동별 bbsplus 보드 tbl_bbs_dong_*,
    보드 코드 불규칙 — 하드코딩), 수원 영통구 12개 동(동별 bbsplus 보드
    tbl_bbs_sub<NN>0301 + dong_nm 매핑 — 구청 메인 메뉴에서 코드표 직접 추출),
    인천 미추홀구 21개 동(공용 board_78 + dept_sq 287~314),
    인천 서해구 16개 동(bbsMsgList.do + bcd=dongnotice, [공지] 고정행 제외,
    1~2페이지 합산), 용인 기흥구 15개 동(동별 dong_XX03.asp, 간헐적 548B
    오류 페이지 — 재시도 필수), 용인 수지구 11개 동(동별 06centerXX03.asp,
    EUC-KR, 작성자 열 필터 — 풍덕천1동 페이지 타동 글 혼합, 고정 공지 제외).
    부평구 22개 동은 봇 검사 페이지로 확인 불가해 이번 단계에서 제외.
    총 30개 구 498개 동 목표. 미추홀구는 2026-12-10 수집 시점에도
    www.michuhol.go.kr이 빈 응답(HTTP 000, http/https·메인/목록 전부)이라
    파서·레지스트리는 12-03 검증 보고서 기준으로 연결하고 수집은 실패 시
    해당 동을 건너뛰고 기록한다.
    화곡5동·화곡7동은 없고 화곡본동이 있다. 상세 링크는
    /<gs_code>/<숫자id>?srchCtgry=&srchStdg=<stdg>&curPage=... 형태
    (방화1동 최신 글 gs101006/325895로 확인). 등촌2동은 첫 페이지 상단에
    번호 없는 공지 2건이 먼저 노출되고, 여러 동에 [전체] 구청 공통 공지가
    반복 노출된다. 단, 목록 HTML 구조는 아직 실측되지 않아(브라우저가
    화면으로만 읽었고 HTML 소스를 주지 않음) 파서는 초안이고 라이브 HTML
    확인 뒤 검증이 필요하다. 2026-11-23 12:44 전체 실행에서 프록시 경유
    라이브 수집으로 20개 동 전부 10건씩 확인됨(200건).
    이 서버 직접 가져오기는 curl로는 빈 응답으로 차단돼(curl 52 Empty reply,
    https/http 모두) 브라우저 경유로 채웠으나, fetch.py는 프록시 경유로
    라이브 수집이 동작한다.
    종로구 17개 동(통합 게시판 1개 + 담당부서 구분, parse_jongno_dong 신규).
    목록 URL: https://www.jongno.go.kr/portal/bbs/selectBoardList.do
    ?bbsId=BBSMSTR_000000000911&menuNo=400222&menuId=400222 (전체 31,063건,
    1페이지 20건). 동별 분리는 담당부서 검색(검색조건 '담당부서' + 동 표기,
    부분일치)으로 하며, 담당부서 표기 매핑 17개 동 전부 라이브 확인됨
    (종로1·2·3·4가동→종로1.2.3.4가동, 종로5·6가동→종로5.6가동,
    창신제1동→창신1동, 창신제2동→창신2동, 창신제3동→창신3동,
    숭인제1동→숭인1동, 숭인제2동→숭인2동). 제목 링크는
    javascript:viewMove('nttId')이고 상세 URL은 selectBoardArticle.do
    ?bbsId=BBSMSTR_000000000911&menuNo=400222&menuId=400222&nttId=... 이다.
    목록 번호(31063 등)는 nttId가 아니다(31063번 = nttId 258245).
    페이지 이동은 javascript:fn_egov_link_page(N) 폼 전송 방식이라 URL
    파라미터로 페이지를 넘길 수 없고, 숨은 폼 필드명은 페이지에서 직접
    확인하지 못해 URL 기반 페이지 순회는 구현하지 않았다. 담당부서 검색
    파라미터명도 미확인이라 검색 URL을 만들지 않고, 파서가 목록 HTML에서
    담당부서 열을 읽어 동별로 거른다. 이 서버 직접 가져오기는 curl로는
    빈 응답으로 차단돼(curl 52 Empty reply, 2026-11-23 확인) 브라우저 경유로
    채웠으나, fetch.py는 프록시 경유로 라이브 수집이 동작한다(2026-11-23
    12:44 전체 실행에서 17개 동 전부 10건씩 확인됨, 170건).
    강서구 fragment가 182건이었던 사유: 화곡1동·화곡4동은 최신 1건씩만
    확인됐었다. 2026-11-23 전체 실행에서 라이브로 18건을 채워 200건이 됐다.
    제외: 용산구(목록 URL 미확인).

출처 (2026-11-18 확인):
  - 성동구청 새소식 RSS: https://www.sd.go.kr/rssBbsNtt.do?bbsNo=183&integrDeptCode=
  - 강남구 공지 RSS: https://www.gangnam.go.kr/portal/bbs/rss.do?bbsId=B_000001
  - 서초구 공지 RSS: https://www.seocho.go.kr/rss/notice.jsp
  - 노원구 공지 RSS: https://www.nowon.kr/www/user/bbs/ND_selectRssList.do?q_bbsCode=1001&q_estnColumn1=11
  - 구로구 새소식 RSS: https://www.guro.go.kr/rssBbsNtt.do?bbsNo=662&integrDeptCode=
  - 금천구 보도자료 RSS: https://www.geumcheon.go.kr/portal/rssBbsNtt.do?key=297&bbsNo=8
  - 대구시 공지 RSS: http://www.daegu.go.kr/icms/rss/feed.do?id=BBS_00029
  - 군위군 알립니다 RSS: http://gunwi.go.kr/programs/board/rss.do?mnu_uid=101
  - 도봉구 동 게시판 RSS: https://www.dobong.go.kr/WDB_common/rss/bbs.asp?code=10009682
  - 하남시 공지 목록: https://www.hanam.go.kr/www/selectBbsNttList.do?key=170&bbsNo=30
  - 가평군 공지 목록: https://www.gp.go.kr/portal/selectBbsNttList.do?key=501&bbsNo=150
  - 군포시 공지 목록: https://www.gunpo.go.kr/www/selectBbsNttList.do?key=3890&bbsNo=675
  - 양주시 공지 목록: https://www.yangju.go.kr/www/selectBbsNttList.do?bbsNo=13&key=202
  - 파주시 새소식 목록: https://www.paju.go.kr/user/plan_news/board/BD_board.list.do?seq=20171219114930714&bbsCd=2001
  - 이천시 공지 목록: https://www.icheon.go.kr/portal/board/post/list.do?bcIdx=698&mid=0401010000
  - 김포시 공지 목록: https://gimpo.go.kr/portal/selectBbsNttList.do?key=3309&bbsNo=56
  - 송파구 공지 목록: https://www.songpa.go.kr/www/selectBbsNttList.do?bbsNo=92&pageUnit=10&key=2775&pageIndex=1
  - 영등포구 공지 목록: https://www.ydp.go.kr/www/selectBbsNttList.do?bbsNo=40&key=2848
  - 종로구 공지 목록: http://jongno.go.kr/portal/bbs/selectBoardList.do?bbsId=BBSMSTR_000000000201&menuId=1752&menuNo=1752
  - 마포구 공지 목록: https://www.mapo.go.kr/site/main/board/notice/list
  - 세종시 공지 목록: https://www.sejong.go.kr/bbs/R0071/list.do
  - 대전 동구 공지 목록: https://donggu.go.kr/dg/kor/article/newsNotice

주의:
  - 제목·날짜·원문 링크만 저장하고 본문을 복사하지 않는다.
  - 한 지역 가져오기가 실패해도 다른 지역은 계속 돌고, 실패한 지역은
    기존 data_nationwide.json의 소식을 유지한다. 가짜 소식은 만들지 않는다.
  - 목록에 보이는 href/onclick 식별자만 쓴다. 추측으로 URL을 만들지 않는다.
    단, onclick 방식(파주·이천·종로·대전 동구)은 해당 사이트 JS에서 확인한
    이동 패턴을 쓰고, 상세 페이지 1건씩 직접 가져와 검증했다.
  - API 키는 환경변수 SEOUL_API_KEY로만 받는다. 코드에 키를 넣지 않는다.

실행:
  python3 scripts/fetch.py
  -> data.json (성동구, 기존과 동일), data_nationwide.json (성동 제외 21곳),
     data_dong.json (20개 구 343개 동)
"""
import base64
import html as html_lib
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from pathlib import Path
from email.utils import parsedate_to_datetime

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data.json"
OUT_NATIONWIDE = ROOT / "data_nationwide.json"
OUT_DONG = ROOT / "data_dong.json"
KST = timezone(timedelta(hours=9))
RSS_URL = "https://www.sd.go.kr/rssBbsNtt.do?bbsNo=183&integrDeptCode="

# 성동구를 제외한, RSS가 살아 있는 것이 확인된 지역들.
# board_note가 있으면 그 게시판 성격(새소식/보도자료)을 source 라벨에 적는다.
FEEDS = [
    {"region": "서울 강남구", "board": "강남구청 공지사항",
     "rss": "https://www.gangnam.go.kr/portal/bbs/rss.do?bbsId=B_000001",
     "list_url": "http://www.gangnam.go.kr/board/B_000001/list.do?mid=ID05_040101"},
    {"region": "서울 서초구", "board": "서초구청 공지사항",
     "rss": "https://www.seocho.go.kr/rss/notice.jsp",
     "list_url": "https://www.seocho.go.kr/site/seocho/ex/bbs/List.do?cbIdx=57"},
    {"region": "서울 노원구", "board": "노원구청 공지사항",
     "rss": "https://www.nowon.kr/www/user/bbs/ND_selectRssList.do?q_bbsCode=1001&q_estnColumn1=11"},
    {"region": "서울 구로구", "board": "구로구청 새소식",
     "rss": "https://www.guro.go.kr/rssBbsNtt.do?bbsNo=662&integrDeptCode=",
     "list_url": "http://www.guro.go.kr/www/sub.do?key=1790"},
    {"region": "서울 금천구", "board": "금천구청 보도자료",
     "rss": "https://www.geumcheon.go.kr/portal/rssBbsNtt.do?key=297&bbsNo=8",
     "list_url": "https://www.geumcheon.go.kr/portal/selectBbsNttList.do?bbsNo=8&key=297",
     "board_note": "보도자료 게시판이다. 공지 게시판(bbsNo)은 별도 확인이 필요하다."},
    {"region": "대구광역시", "board": "대구시 공지사항",
     "rss": "http://www.daegu.go.kr/icms/rss/feed.do?id=BBS_00029",
     "list_url": "https://www.daegu.go.kr/index.do?menu_id=00000854&menu_link=/icms/bbs/selectBoardList.do?bbsId=BBS_00029"},
    {"region": "대구 군위군", "board": "군위군 알립니다",
     "rss": "http://gunwi.go.kr/programs/board/rss.do?mnu_uid=101"},
    {"region": "서울 도봉구", "board": "도봉구 동 게시판(방학1동)",
     "rss": "https://www.dobong.go.kr/WDB_common/rss/bbs.asp?code=10009682",
     "board_note": "동 게시판이다. 본청 공지 게시판이 아니다. 최신이 2026-11-12로 일주일 전이다."},
]

# 목록 HTML 파싱이 확인된 지역들. kind별 파서(아래 LIST_PARSERS)를 쓴다.
# bbs: selectBbsNttList.do 계열 — 제목 <a>의 href에 nttNo가 있다.
# sejong: href에 불투명 nttId가 있다. href를 그대로 쓴다.
# donggu: 제목 <a>의 href는 '#', onclick article.view('<seq>')에서 seq를 쓴다.
# paju: onclick jsView('2001', '<seq>', ...)에서 seq를 쓴다.
# icheon: data-req-get-p-idx에서 idx를 쓴다.
# jongno: javascript:viewMove('<nttId>')에서 nttId를 쓴다.
# mapo: 제목 <a>의 href가 /site/main/board/notice/<숫자> 형태이다.
LIST_SOURCES = [
    {"region": "경기 하남시", "board": "하남시청 공지사항", "kind": "bbs",
     "list_url": "https://www.hanam.go.kr/www/selectBbsNttList.do?key=170&bbsNo=30",
     "bbs_no": 30},
    {"region": "경기 가평군", "board": "가평군청 공지사항", "kind": "bbs",
     "list_url": "https://www.gp.go.kr/portal/selectBbsNttList.do?key=501&bbsNo=150",
     "bbs_no": 150},
    {"region": "경기 군포시", "board": "군포시청 공지사항", "kind": "bbs",
     "list_url": "https://www.gunpo.go.kr/www/selectBbsNttList.do?key=3890&bbsNo=675",
     "bbs_no": 675},
    {"region": "경기 양주시", "board": "양주시청 공지사항", "kind": "bbs",
     "list_url": "https://www.yangju.go.kr/www/selectBbsNttList.do?bbsNo=13&key=202",
     "bbs_no": 13},
    {"region": "경기 파주시", "board": "파주시청 새소식", "kind": "paju",
     "list_url": "https://www.paju.go.kr/user/plan_news/board/BD_board.list.do?seq=20171219114930714&bbsCd=2001"},
    {"region": "경기 이천시", "board": "이천시청 공지사항", "kind": "icheon",
     "list_url": "https://www.icheon.go.kr/portal/board/post/list.do?bcIdx=698&mid=0401010000"},
    {"region": "경기 김포시", "board": "김포시청 공지사항", "kind": "bbs",
     "list_url": "https://gimpo.go.kr/portal/selectBbsNttList.do?key=3309&bbsNo=56",
     "bbs_no": 56,
     "board_note": "최근 글이 하성면 위주라 시 전체 게시판인지 추후 재확인 필요. RSS 버튼은 있으나 피드가 404이다."},
    {"region": "서울 송파구", "board": "송파구청 공지사항", "kind": "bbs",
     "list_url": "https://www.songpa.go.kr/www/selectBbsNttList.do?bbsNo=92&pageUnit=10&key=2775&pageIndex=1",
     "bbs_no": 92,
     "board_note": "http는 리다이렉트 페이지만 반환하므로 https로 가져온다."},
    {"region": "서울 영등포구", "board": "영등포구청 공지사항", "kind": "bbs",
     "list_url": "https://www.ydp.go.kr/www/selectBbsNttList.do?bbsNo=40&key=2848",
     "bbs_no": 40},
    {"region": "서울 종로구", "board": "종로구청 공지사항", "kind": "jongno",
     "list_url": "http://jongno.go.kr/portal/bbs/selectBoardList.do?bbsId=BBSMSTR_000000000201&menuId=1752&menuNo=1752"},
    {"region": "서울 마포구", "board": "마포구청 공지사항", "kind": "mapo",
     "list_url": "https://www.mapo.go.kr/site/main/board/notice/list"},
    {"region": "세종특별자치시", "board": "세종시청 공지사항", "kind": "sejong",
     "list_url": "https://www.sejong.go.kr/bbs/R0071/list.do"},
    {"region": "대전 동구", "board": "대전 동구청 공지사항", "kind": "donggu",
     "list_url": "https://donggu.go.kr/dg/kor/article/newsNotice"},
]

# ---------------------------------------------------------------------------
# 동 행정복지센터 '우리동 소식' (v0.6)
# ---------------------------------------------------------------------------
# 성동구 17개 동: 동별 서브사이트 + 동별 게시판(selectBbsNttList.do 계열).
#   2026-11-19 확인. 마장동만 pageUnit=8, 나머지는 10. 직접 가져오기는 끊긴다.
# 송파구 27개 동: 게시판 1개(bbsNo=36, key=2619) 공유, 동 이름 카테고리 필터.
#   2026-11-19 전수 확인. 서버 직접 가져오기 HTTP 200. 26개가 아니라 27개(위례동 포함).
#   동별 레지스트리는 sources_dong.yaml에도 기록돼 있다.
SEONGDONG_DONGS = [
    ("금호1가동", "geumho1ga", 277, 2570),
    ("금호2.3가동", "geumho23ga", 280, 2594),
    ("금호4가동", "geumho4ga", 283, 2618),
    ("마장동", "majang", 292, 2690),
    ("사근동", "sageun", 298, 2738),
    ("성수1가제1동", "seongsu1ga1", 301, 2762),
    ("성수1가제2동", "seongsu1ga2", 304, 2786),
    ("성수2가제1동", "seongsu2ga1", 307, 2810),
    ("성수2가제3동", "seongsu2ga3", 310, 2834),
    ("송정동", "songjeong", 313, 2858),
    ("옥수동", "oksu", 295, 2714),
    ("왕십리도선동", "wangsimnidoseon", 319, 2906),
    ("왕십리제2동", "wangsimni2", 316, 2882),
    ("용답동", "yongdap", 322, 2930),
    ("응봉동", "eungbong", 274, 2546),
    ("행당제1동", "haengdang1", 286, 2642),
    ("행당제2동", "haengdang2", 289, 2666),
]

SONGPA_DONGS = [
    "가락1동", "가락2동", "가락본동", "거여1동", "거여2동",
    "마천1동", "마천2동", "문정1동", "문정2동", "방이1동", "방이2동",
    "삼전동", "석촌동", "송파1동", "송파2동", "오금동", "오륜동",
    "위례동", "잠실2동", "잠실3동", "잠실4동", "잠실6동", "잠실7동",
    "잠실본동", "장지동", "풍납1동", "풍납2동",
]

# 노원구 19개 동: 구청 통합 게시판 '부서·동 소식'(q_bbsCode=1103).
#   2026-11-19 확인. 목록 URL 1개를 페이지 순회하며 담당부서로 동을 나눈다.
#   제목 앞 '[ 동명 ]' 태그만 믿으면 안 된다. 담당부서(목록) ≒ 상세 태그 > 제목 접두사.
#   동명 표기가 제각각이라(상계3.4동/상계3·4동/상계 3.4 동) 정규화해서 비교한다.
#   날짜는 목록에 비어 있는 경우가 많아 q_bbscttSn 앞 8자리(YYYYMMDD)에서 파생한다.
NOWON_DONGS = [
    "월계1동", "월계2동", "월계3동", "공릉1동", "공릉2동",
    "하계1동", "하계2동", "중계본동", "중계1동", "중계2·3동", "중계4동",
    "상계1동", "상계2동", "상계3·4동", "상계5동", "상계6·7동",
    "상계8동", "상계9동", "상계10동",
]
NOWON_LIST_URL = "https://www.nowon.kr/www/user/bbs/BD_selectBbsList.do?q_bbsCode=1103"

# 강남구 22개 동: 동별 센터 게시판(B_000282), 동 식별은 office 코드.
#   2026-11-19 확인. 목록 URL은 office-only 형태(list.do?office=...)로, 서버가
#   표준 URL(list.do?mid=MC...&office=...)로 302 리다이렉트한다. 서버 직접 가져오기 된다.
GANGNAM_DONGS = [
    ("신사동", "3220040"), ("논현1동", "3220041"), ("논현2동", "3220042"),
    ("삼성1동", "3220047"), ("삼성2동", "3220048"), ("대치1동", "3220049"),
    ("대치2동", "3220050"), ("대치4동", "3220052"), ("역삼1동", "3220053"),
    ("역삼2동", "3220054"), ("도곡1동", "3220055"), ("도곡2동", "3220056"),
    ("개포1동", "3220057"), ("개포2동", "3220058"), ("개포4동", "3220060"),
    ("세곡동", "3220061"), ("일원본동", "3220062"), ("일원1동", "3220063"),
    ("수서동", "3220065"), ("압구정동", "3220141"), ("청담동", "3220142"),
    ("개포3동", "3220272"),
]

# 관악구 21개 동: 게시판 1개(cbIdx=366, '우리동소식') 공유, deptCode로 동 구분.
#   2026-11-19 확인. 서버 직접 가져오기 HTTP 200. deptCode는 구청 메인 페이지의
#   동 선택 <option>에서 확인했고, 21개 동 목록을 전부 직접 가져와 페이지 제목으로 검증했다.
#   상세 URL은 목록 행의 onclick doBbsFView('366','<bcIdx>','16010100','<parentSeq>')에서 확인.
GWANAK_DONGS = [
    ("낙성대동", "D3200157"), ("난곡동", "D3200169"), ("난향동", "D3200163"),
    ("남현동", "D3200052"), ("대학동", "D3200168"), ("미성동", "D3200162"),
    ("보라매동", "D3200150"), ("삼성동", "D3200167"), ("서림동", "D3200166"),
    ("서원동", "D3200164"), ("성현동", "D3200152"), ("신림동", "D3200159"),
    ("신사동", "D3200160"), ("신원동", "D3200165"), ("은천동", "D3200151"),
    ("인헌동", "D3200158"), ("조원동", "D3200161"), ("중앙동", "D3200153"),
    ("청룡동", "D3200156"), ("청림동", "D3200154"), ("행운동", "D3200155"),
]

# 강동구 19개 동: 동별 서브사이트(/web/dongrenew/{slug}/main) 아래 '우리동소식'
#   섹션의 동별 '새소식' 게시판. 2026-11-19 확인. 서버 직접 가져오기 HTTP 200.
#   상세 URL은 목록 행의 <a class="art" href="/web/dongrenew/bbs{slug}/news_{slug}/{id}?...">를 그대로 쓴다.
GANGDONG_DONGS = [
    ("강일동", "gangil"), ("고덕1동", "godeog1"), ("고덕2동", "godeog2"),
    ("길동", "gil"), ("둔촌1동", "dunchon1"), ("둔촌2동", "dunchon2"),
    ("명일1동", "myeongil1"), ("명일2동", "myeongil2"),
    ("상일1동", "sangil"), ("상일2동", "sangil2"),
    ("성내1동", "seongnae1"), ("성내2동", "seongnae2"), ("성내3동", "seongnae3"),
    ("암사1동", "amsa1"), ("암사2동", "amsa2"), ("암사3동", "amsa3"),
    ("천호1동", "cheonho1"), ("천호2동", "cheonho2"), ("천호3동", "cheonho3"),
]

# 광진구 15개 동: 동별 서브사이트 + 동별 게시판 B0000127 '우리마을소식'.
#   2026-11-19 확인. 서버 직접 가져오기 HTTP 200. 목록은 <div class="bdList"> 구조.
#   1페이지는 고정글만 나오고 최신 일반글이 2페이지에 섞여 있어 1~3페이지를 합쳐
#   날짜 내림차순 상위 10개를 뽑는다. 고정글도 최신 실제 글이라 포함한다.
GWANGJIN_DONGS = [
    ("중곡1동", "01", "600009"), ("중곡2동", "02", "600209"), ("중곡3동", "03", "600309"),
    ("중곡4동", "04", "600409"), ("능동", "05", "600509"), ("구의1동", "06", "600609"),
    ("구의2동", "07", "600709"), ("구의3동", "08", "600809"), ("광장동", "09", "600909"),
    ("자양1동", "10", "601009"), ("자양2동", "11", "601109"), ("자양3동", "12", "601209"),
    ("자양4동", "13", "601309"), ("화양동", "14", "601409"), ("군자동", "15", "601509"),
]

# 동대문구 15개 동: 구청 공유 게시판 1개(bbsNo=72, key=390) + 동 이름 카테고리 필터.
#   송파구(bbsNo=36) 패턴과 동일해 parse_bbs_list를 재사용한다. 2026-11-19 확인.
#   서버 직접 가져오기 HTTP 200. 동 카테고리 15개는 목록 페이지의 '동 선택' 옵션에서 확인했다.
DONGDAEMUN_DONGS = [
    "신설동", "용두동", "제기동", "전농1동", "전농2동", "답십리1동", "답십리2동",
    "장안1동", "장안2동", "청량리동", "회기동", "휘경1동", "휘경2동", "이문1동", "이문2동",
]
DONGDAEMUN_BBS_NO = 72
DONGDAEMUN_KEY = 390

# 동작구 15개 동: 동별 서브사이트 + 동별 게시판 B0000301 '동네소식'.
#   2026-11-19 확인. 서버 직접 가져오기 HTTP 200. 목록은 <tr> 행
#   [번호|공지, 제목, 동, 날짜, 조회수], 상세 링크는 view.do?nttId=... 이다.
#   고정글(공지) 행도 최신 실제 글이라 포함하고 nttId로 중복을 제거한다.
#   게시판 글 수가 적어 1페이지에 10개가 안 차는 동이 있어 1~3페이지를 합친다.
#   동작동은 법정동이라 별도 동 페이지가 없다. 행정동 사당2동이 관할한다.
DONGJAK_DONGS = [
    ("노량진1동", "01", "800107"), ("노량진2동", "02", "800207"), ("상도1동", "03", "800307"),
    ("상도2동", "04", "800407"), ("상도3동", "05", "800507"), ("상도4동", "06", "800607"),
    ("흑석동", "07", "800707"), ("사당1동", "08", "800807"), ("사당2동", "09", "800907"),
    ("사당3동", "10", "801007"), ("사당4동", "11", "801107"), ("사당5동", "12", "801207"),
    ("대방동", "13", "801307"), ("신대방1동", "14", "801407"), ("신대방2동", "15", "801507"),
]

# 서대문구 14개 동: 동별 서브사이트 시민게시판 '우리동소식'.
#   2026-11-19 확인. 서버 직접 가져오기 HTTP 200. 단, 페이지는 EUC-KR이다.
#   meta에는 utf-8이 적혀 있어도 실제 바이트는 EUC-KR이라 fetch_html()을 그대로
#   쓰면 한글이 깨진다. _fetch_euckr()로 바이트를 받아 euc-kr로 직접 디코드한다.
#   제목 링크는 javascript:goView('{seq}') 형태라 상세 URL은
#   .../notice.do?mode=view&sdmBoardSeq={seq} 패턴으로 구성한다(충현동 seq 317274로 검증).
SEODAEMUN_DONGS = [
    ("충현동", "ch"), ("천연동", "cy"), ("북아현동", "bah"), ("신촌동", "sc"),
    ("연희동", "yh"), ("홍제1동", "hj1"), ("홍제2동", "hj2"), ("홍제3동", "hj3"),
    ("홍은1동", "he1"), ("홍은2동", "he2"), ("남가좌1동", "ngj1"), ("남가좌2동", "ngj2"),
    ("북가좌1동", "bgj1"), ("북가좌2동", "bgj2"),
]

# 성북구 20개 동: 구청 공유 게시판 1개(bbsNo=90, key=6171, '우리 동 소식') +
#   동 이름 카테고리(searchCtgry) 필터. 송파구 패턴과 동일해 parse_bbs_list를 재사용한다.
#   2026-11-19 확인. 서버 직접 가져오기 HTTP 200. 20개 동 연속 요청 시 0.5초 간격을 둔다.
SEONGBUK_DONGS = [
    "성북동", "삼선동", "동선동", "돈암1동", "돈암2동", "안암동", "보문동",
    "정릉1동", "정릉2동", "정릉3동", "정릉4동", "길음1동", "길음2동",
    "월곡1동", "월곡2동", "장위1동", "장위2동", "장위3동", "석관동", "종암동",
]
SEONGBUK_BBS_NO = 90
SEONGBUK_KEY = 6171

# 양천구 18개 동: 동별 서브사이트(/dong/<slug>/main.do) 안에 동별 게시판 '우리동소식'.
#   게시판 식별자 cbIdx가 동마다 다르다. 2026-11-19 확인. 서버 직접 가져오기 HTTP 200.
#   목록 1페이지에는 상단 고정글(동마다 0~4건)이 포함돼 일반글이 10건이 안 되므로
#   2페이지까지 본다. 고정글은 <tr class="notice"> 행이라 건너뛴다.
#   신정5동은 없다. 양천구 행정동은 18개이다.
YANGCHEON_DONGS = [
    ("목1동", "mok01", 423), ("목2동", "mok02", 431),
    ("목3동", "mok03", 438), ("목4동", "mok04", 445),
    ("목5동", "mok05", 452),
    ("신월1동", "sinwol01", 508), ("신월2동", "sinwol02", 515),
    ("신월3동", "sinwol03", 522), ("신월4동", "sinwol04", 529),
    ("신월5동", "sinwol05", 536), ("신월6동", "sinwol06", 543),
    ("신월7동", "sinwol07", 550),
    ("신정1동", "sinjeong01", 459), ("신정2동", "sinjeong02", 466),
    ("신정3동", "sinjeong03", 473), ("신정4동", "sinjeong04", 480),
    ("신정6동", "sinjeong06", 494), ("신정7동", "sinjeong07", 501),
]

# 은평구 16개 동: 구청 공유 게시판 1개(bbsNo=43, key=745, '동주민센터 공지사항') +
#   동 이름 카테고리(searchCtgry) 필터. 성북구·송파구와 같은 방식이라 parse_bbs_list를 재사용한다.
#   2026-11-19 확인. 서버 직접 가져오기가 되나 간헐적으로 타임아웃이 난다(16개 동 중 5개 동이
#   한 번씩 TimeoutError, 재시도하면 성공). 재시도 3회 + 요청 간 0.8초 간격을 둔다.
#   호스트는 반드시 ep.go.kr(www 없음)로 할 것. www.ep.go.kr로는 417이 난다.
EUNPYEONG_DONGS = [
    "녹번동", "불광1동", "불광2동", "갈현1동", "갈현2동", "구산동", "대조동",
    "응암1동", "응암2동", "응암3동", "역촌동", "신사1동", "신사2동",
    "증산동", "수색동", "진관동",
]
EUNPYEONG_BBS_NO = 43
EUNPYEONG_KEY = 745

# 서초구 18개 동: 동별 공지사항은 구 공지 게시판(cbIdx=57)을 dongCode로 필터한 DongList.
#   2026-11-19 확인. 서버 직접 가져오기 HTTP 200. 서초1동만 별도 '1동 소식'
#   게시판(cbIdx=442)이 있으나 다른 17개 동에는 없어 균일하게 DongList를 쓴다.
#   상세 URL은 목록 href의 소문자 bcidx를 DongMain 검증 형태
#   DongView.do?cbIdx=57&bcIdx={id}&dongCode={code}로 구성한다(bcIdx 412276 검증).
#   낡은 동: 반포본동 최신 2026-08-25, 잠원동 2026-09-03, 내곡동 2026-09-23.
SEOCHO_DONGS = [
    ("서초1동", "v0"), ("서초2동", "v1"), ("서초3동", "v2"), ("서초4동", "v3"),
    ("잠원동", "v4"), ("반포본동", "v5"), ("반포1동", "v6"), ("반포2동", "v7"),
    ("반포3동", "v8"), ("반포4동", "v9"), ("방배본동", "va"), ("방배1동", "vb"),
    ("방배2동", "vc"), ("방배3동", "vd"), ("방배4동", "ve"), ("양재1동", "vf"),
    ("양재2동", "vg"), ("내곡동", "vh"),
]

# 영등포구 18개 동: 동마다 bbsNo·key가 다른 동별 '우리동 소식' 게시판.
#   2026-11-19 확인. 서버 직접 가져오기 HTTP 200. parse_bbs_list를 재사용한다.
#   bbsNo=60 공유 게시판은 별개 게시판이라 쓰지 않는다. 18개 동 최신이 모두 2026-10-15~11-19.
YEONGDEUNGPO_DONGS = [
    ("영등포본동", 56, 4914), ("영등포동", 61, 2966),
    ("여의동", 66, 2983), ("당산1동", 71, 3000),
    ("당산2동", 76, 3017), ("도림동", 81, 3034),
    ("문래동", 86, 3051), ("양평1동", 91, 3068),
    ("양평2동", 96, 3085), ("신길1동", 101, 3102),
    ("신길3동", 106, 3119), ("신길4동", 111, 3136),
    ("신길5동", 116, 3153), ("신길6동", 121, 3170),
    ("신길7동", 126, 3187), ("대림1동", 131, 3204),
    ("대림2동", 136, 3221), ("대림3동", 141, 3238),
]

# 마포구 16개 동: 동별 서브사이트(/site/{slug}/home) 아래 '우리동네소식' 게시판.
#   2026-11-19 확인. 서버 직접 가져오기 HTTP 200. 염리동 슬러그는 yeomni이다
#   (yeomri는 구청 대표사이트로 리다이렉트된다). 상세 URL은 bare 형태
#   /site/{slug}/board/townnews/{id}로 쓴다(공덕동 3265번 검증).
#   낡은 동: 연남동 최신 2026-08-28.
MAPO_DONGS = [
    ("공덕동", "gongdeok"), ("아현동", "ahyeon"), ("도화동", "dohwa"),
    ("용강동", "yonggang"), ("대흥동", "daeheung"), ("염리동", "yeomni"),
    ("신수동", "sinsu"), ("서강동", "seogang"), ("서교동", "seogyo"),
    ("합정동", "hapjeong"), ("망원1동", "mangwon1"), ("망원2동", "mangwon2"),
    ("연남동", "yeonnam"), ("성산1동", "seongsan1"), ("성산2동", "seongsan2"),
    ("상암동", "sangam"),
]

# 도봉구 14개 동: 동별 bbs.asp?code={code} '동 소식 공지사항' 게시판.
#   2026-11-19 확인. 서버 직접 가져오기 HTTP 200. 상세 URL은
#   bbs.asp?bmode=D&pcode={pcode}&code={code}이다. 방학1동 RSS(code=10009682)는
#   data_nationwide.json의 구청급 게시판과 별개이다.
DOBONG_DONGS = [
    ("쌍문1동", "10009626"),
    ("쌍문2동", "10009640"),
    ("쌍문3동", "10009654"),
    ("쌍문4동", "10009668"),
    ("방학1동", "10009682"),
    ("방학2동", "10009696"),
    ("방학3동", "10009710"),
    ("창1동", "10009724"),
    ("창2동", "10009738"),
    ("창3동", "10009752"),
    ("창4동", "10009766"),
    ("창5동", "10009780"),
    ("도봉1동", "10009794"),
    ("도봉2동", "10009808"),
]

# 강북구 13개 동: 동별 게시판 B0000199 '우리동소식', menuNo·dongCd로 동 구분.
#   2026-11-19 확인. 목록 URL은 동 메인 페이지의 '우리동소식' 앵커에서 확인했다.
#   curl로는 gangbuk.go.kr:18000 직접 가져오기 HTTP 200이나, 이 서버 urllib로는
#   프록시에서 :18000이 막혀 실패할 수 있다. 실패 시 기존 소식을 유지한다.
#   낡은 동: 수유1동 최신 2026-11-03.
GANGBUK_DONGS = [
    ("삼양동", "01", "600042"),
    ("미아동", "02", "600016"),
    ("송중동", "03", "600040"),
    ("송천동", "04", "600060"),
    ("삼각산동", "05", "600092"),
    ("번1동", "06", "600109"),
    ("번2동", "07", "600126"),
    ("번3동", "08", "600143"),
    ("수유1동", "09", "600160"),
    ("수유2동", "10", "600177"),
    ("수유3동", "11", "600194"),
    ("우이동", "12", "600211"),
    ("인수동", "13", "600228"),
]

# 구로구 16개 동: 구청 공유 게시판 1개(bbsNo=794, '우리동 소식') + 동 이름 카테고리 필터.
#   2026-11-19 확인. 서버 직접 가져오기 HTTP 200. parse_bbs_list를 재사용한다.
#   동별 key는 동 서브페이지의 '우리동 소식' 메뉴 링크에서 확인했다.
#   구로구는 15개가 아니라 16개 동이다(신도림동 포함, 천왕동은 법정동).
#   낡은 동: 가리봉동 최신 2026-05-04, 신도림동·수궁동·항동 2026-09-23~30.
GURO_BBS_NO = 794

# (동명, board key, 서브페이지 key, 동 코드)
GURO_DONGS = [
    ("신도림동", 3049, 1942, "D3160041"),
    ("구로1동", 1955, 1951, "D3160042"),
    ("구로2동", 1964, 1960, "D3160043"),
    ("구로3동", 1973, 1969, "D3160044"),
    ("구로4동", 1983, 1978, "D3160045"),
    ("구로5동", 1992, 1987, "D3160046"),
    ("가리봉동", 2001, 1996, "D3160144"),
    ("고척1동", 2010, 2005, "D3160051"),
    ("고척2동", 2019, 2014, "D3160052"),
    ("개봉1동", 2028, 2023, "D3160053"),
    ("개봉2동", 2037, 2032, "D3160054"),
    ("개봉3동", 2046, 2041, "D3160055"),
    ("오류1동", 2055, 2050, "D3160057"),
    ("오류2동", 2064, 2059, "D3160058"),
    ("수궁동", 2073, 2068, "D3160059"),
    ("항동", 2082, 2077, "D3160252"),
]

# 금천구 10개 동: 구청 공유 게시판 1개(bbsNo=4) + 동 주민센터 부서코드(searchDeptCode) 필터.
#   2026-11-19 확인. 서버 직접 가져오기 HTTP 200. parse_bbs_list를 재사용한다.
#   동별 key·부서코드는 동 소개 페이지의 '공지사항' 탭 링크에서 확인했다.
#   보조 게시판 '골목회의'(bbsNo=150128)는 일부 동에서만 확인돼 이번 단계에서는 수집하지 않는다.
#   낡은 동: 시흥5동 최신 2026-10-08.
GEUMCHEON_BBS_NO = 4

# (동명, 소개 페이지 contents key, 공지사항 탭 key, 부서코드, 골목회의 key|None)
GEUMCHEON_DONGS = [
    ("가산동", 651, 653, "31700420000", 2222),
    ("독산1동", 661, 663, "31700430000", 2223),
    ("독산2동", 669, 671, "31700440000", 2224),
    ("독산3동", 677, 679, "31700450000", 2225),
    ("독산4동", 685, 687, "31700460000", 2226),
    ("시흥1동", 693, 695, "31700490000", 2227),
    ("시흥2동", 701, 703, "31700500000", None),
    ("시흥3동", 709, 711, "31700510000", None),
    ("시흥4동", 717, 719, "31700520000", None),
    ("시흥5동", 726, 728, "31700530000", 2231),
]

# 중구 15개 동: 동별 CMS 게시판(content.do?cmsid, '우리동 소식').
#   2026-11-20 확인. cmsid 13300(소공동)~13331(중림동) 연속.
#   이 서버 직접 가져오기는 차단(RemoteDisconnected)이라 브라우저 경유로 채웠다.
#   목록 텍스트에 개별 글 cid가 노출되지 않아 원문 링크는 목록 URL(url_kind=list).
#   상세 URL 패턴 content.do?cmsid=<id>&mode=view&cid=<9~10자리>는 실링크로 확인됐으나
#   cid 추출 정규식은 실측 HTML 미검증이라, 매칭될 때만 상세 URL을 쓰고 아니면 목록 URL이다.
#   회현동·광희동은 게시판 번호가 재구성됐을 가능성이 있어 번호가 아닌 cid(또는 제목+날짜)로 중복 판정한다.
# (동명, slug, cmsid)
JUNGGU_DONGS = [
    ("소공동", "sogong", "13300"),
    ("회현동", "hoehyeon", "13318"),
    ("명동", "myeong", "13319"),
    ("필동", "pil", "13320"),
    ("장충동", "jangchung", "13321"),
    ("광희동", "gwanghui", "13322"),
    ("을지로동", "euljiro", "13323"),
    ("신당동", "sindang", "13324"),
    ("다산동", "dasan", "13325"),
    ("약수동", "yaksoo", "13326"),
    ("청구동", "cheonggu", "13327"),
    ("신당제5동", "sindang5", "13328"),
    ("동화동", "donghwa", "13329"),
    ("황학동", "hwanghak", "13330"),
    ("중림동", "jungnim", "13331"),
]

# 중랑구 동별 '우리동소식'(B0000262)
#   2026-11-21 라이브 브라우저 실측. 옛 호스트 dong.jungnang.seoul.kr는 죽었고
#   (DNS 조회 불가), https://www.jungnang.go.kr/dong/… 로 이전됐다.
#   menuNo는 실측값이다: 500011+(code-1)*100 규칙이 아님.
#   면목제2동은 500111이 아니라 500110, 이후 동도 500210/500310… 식으로 10 단위.
#   이 서버 직접 가져오기는 빈 응답으로 차단돼(curl 52 Empty reply) 브라우저 경유로 채운다.
# (동명, menu_no, dong_code)
JUNGNANG_DONGS = [
    ("면목본동", "500011", "01"),
    ("면목제2동", "500110", "02"),
    ("면목제3·8동", "500210", "03"),
    ("면목제4동", "500310", "04"),
    ("면목제5동", "500410", "05"),
    ("면목제7동", "500510", "06"),
    ("상봉제1동", "500610", "07"),
    ("상봉제2동", "500710", "08"),
    ("중화제1동", "500810", "09"),
    ("중화제2동", "500910", "10"),
    ("묵제1동", "501010", "11"),
    ("묵제2동", "501110", "12"),
    ("망우본동", "501210", "13"),
    ("망우제3동", "501310", "14"),
    ("신내1동", "501410", "15"),
    ("신내2동", "501510", "16"),
]

# 강서구 동별 '우리동 소식'(새 gs 코드 방식)
#   2026-11-23 라이브 브라우저 실측(화곡4동 gs101906?srchStdg=STDG_17,
#   화곡1동 gs101606?srchStdg=STDG_14, 최신 글 2026-11-23자).
#   옛 동 페이지(site/dong/index.jsp?dnum=9&dcode=HG4)는 빈 화면으로 폐기.
#   구청 메인에 '우리동 소식' 위젯은 없다.
#   화곡5동·화곡7동은 존재하지 않고 화곡본동이 있다(20개 동).
#   목록 URL: https://www.gangseo.seoul.kr/<gs_code>?srchStdg=<stdg>.
#   상세 링크: /<gs_code>/<숫자id>?srchCtgry=&srchStdg=<stdg>&curPage=...
#   (방화1동 최신 글 gs101006/325895로 확인).
#   목록 HTML 구조는 아직 실측되지 않아 parse_gangseo는 초안이다.
#   이 서버 직접 가져오기는 빈 응답으로 차단돼(curl 52 Empty reply) 브라우저 경유로 채운다.
# (동명, gs_code, stdg)
GANGSEO_DONGS = [
    ("가양1동", "gs100206", "STDG_1"),
    ("가양2동", "gs100306", "STDG_2"),
    ("가양3동", "gs100406", "STDG_3"),
    ("공항동", "gs100506", "STDG_4"),
    ("등촌1동", "gs100606", "STDG_5"),
    ("등촌2동", "gs100706", "STDG_6"),
    ("등촌3동", "gs100806", "STDG_7"),
    ("발산1동", "gs100906", "STDG_8"),
    ("방화1동", "gs101006", "STDG_9"),
    ("방화2동", "gs101106", "STDG_10"),
    ("방화3동", "gs101206", "STDG_11"),
    ("염창동", "gs101406", "STDG_12"),
    ("우장산동", "gs101306", "STDG_13"),
    ("화곡1동", "gs101606", "STDG_14"),
    ("화곡2동", "gs101706", "STDG_15"),
    ("화곡3동", "gs101806", "STDG_16"),
    ("화곡4동", "gs101906", "STDG_17"),
    ("화곡6동", "gs102006", "STDG_18"),
    ("화곡8동", "gs102106", "STDG_19"),
    ("화곡본동", "gs101506", "STDG_20"),
]

# 종로구 동주민센터소식: 통합 게시판 1개 + 담당부서 열로 동 구분(노원구형).
#   2026-11-23 라이브 브라우저 실측. 목록 URL:
#   https://www.jongno.go.kr/portal/bbs/selectBoardList.do
#   ?bbsId=BBSMSTR_000000000911&menuNo=400222&menuId=400222 (전체 31,063건,
#   1페이지 20건). 동별 분리는 담당부서 검색(검색조건 '담당부서' + 동 표기,
#   부분일치)으로 한다. 담당부서 표기 매핑 17개 동 전부 확인됨.
#   하단 선택란의 공식 동명은 '종로1ㆍ2ㆍ3ㆍ4가동', '종로5ㆍ6가동',
#   '창신제1동', '창신제2동', '창신제3동', '숭인제1동', '숭인제2동' 등이다.
#   제목 링크는 javascript:viewMove('nttId')이고 상세 URL은
#   selectBoardArticle.do?bbsId=BBSMSTR_000000000911&menuNo=400222
#   &menuId=400222&nttId=<nttId> 이다. 목록 번호(31063 등)는 nttId가 아니다
#   (31063번 = nttId 258245). 페이지 이동은 javascript:fn_egov_link_page(N)
#   폼 전송 방식이라 URL 파라미터로 페이지를 넘길 수 없고, 숨은 폼 필드명은
#   페이지에서 직접 확인하지 못했다 — URL 기반 페이지 순회는 구현하지 않았다.
#   이 서버 직접 가져오기는 빈 응답으로 차단돼(curl 52 Empty reply,
#   2026-11-23 확인) 브라우저 경유로 채운다.
# (동명, 담당부서 표기)
JONGNO_DONGS = [
    ("청운효자동", "청운효자동"),
    ("사직동", "사직동"),
    ("삼청동", "삼청동"),
    ("부암동", "부암동"),
    ("평창동", "평창동"),
    ("무악동", "무악동"),
    ("교남동", "교남동"),
    ("가회동", "가회동"),
    ("종로1·2·3·4가동", "종로1.2.3.4가동"),
    ("종로5·6가동", "종로5.6가동"),
    ("이화동", "이화동"),
    ("혜화동", "혜화동"),
    ("창신제1동", "창신1동"),
    ("창신제2동", "창신2동"),
    ("창신제3동", "창신3동"),
    ("숭인제1동", "숭인1동"),
    ("숭인제2동", "숭인2동"),
]

JONGNO_DONG_BBS_ID = "BBSMSTR_000000000911"
JONGNO_DONG_MENU_NO = 400222
JONGNO_DONG_LIST_URL = (
    "https://www.jongno.go.kr/portal/bbs/selectBoardList.do"
    "?bbsId=BBSMSTR_000000000911&menuNo=400222&menuId=400222"
)

# 수원 권선구 동별 '우리동 소식' — 동별 bbsplus 게시판 12개.
#   2026-12-03 라이브 검증. 통합 게시판이 아님(11-30 조사 정정).
#   목록 URL: https://ksun.suwon.go.kr/bbsplus/lst.asp?mnuflag=&code=<보드코드>
#   &skin_div=no (세류1·2·3동만 &dong=세류N동 추가). 15행/페이지,
#   날짜 2026.12.01 형식. 상세 URL: /bbsplus/vw.asp?code=<보드코드>
#   &skin_div=&no=<상세번호>&bd_gubn=1&page=1 (상세번호 ≠ 목록 번호).
#   보드 코드 불규칙 — 하드코딩. 세류2·3은 'dong_' 없음, 호매실은
#   gumho 철자 주의. 긴 제목은 목록에서 '...'으로 잘림 — 상세 페이지에서
#   전체 제목을 채운다(<title>에서 추출).
# (동명, 보드코드, dong 파라미터 — 세류1·2·3동만)
SUWON_GWONSEON_DONGS = [
    ("세류1동", "tbl_bbs_dong_seryu1", "세류1동"),
    ("세류2동", "tbl_bbs_seryu2", "세류2동"),
    ("세류3동", "tbl_bbs_seryu3", "세류3동"),
    ("평동", "tbl_bbs_dong_pyeong", None),
    ("서둔동", "tbl_bbs_dong_seodun", None),
    ("구운동", "tbl_bbs_dong_guun", None),
    ("호매실동", "tbl_bbs_dong_gumho", None),
    ("권선1동", "tbl_bbs_dong_gwonseon1", None),
    ("권선2동", "tbl_bbs_dong_gwonseon2", None),
    ("곡선동", "tbl_bbs_dong_gokseon", None),
    ("입북동", "tbl_bbs_dong_ipbuk", None),
    ("금곡동", "tbl_bbs_dong_geumgok", None),
]

# 수원 영통구 동별 '동소식' — 동별 bbsplus 게시판 12개.
#   2026-12-03 라이브 검증. 목록 URL:
#   https://yt.suwon.go.kr/_bbsplus/list.asp?code=tbl_bbs_sub<NN>0301
#   &dong_gubun=Y&dong_div=1&dong_nm=<N>&dong_cn=1. 10행/페이지,
#   날짜 2026.11.25 형식, 작성자 칸이 동 이름. 상세 URL의 no는 base64
#   인코딩(예: MTI0NSAg = "1245 ") — href 그대로 쓴다.
#   코드표는 2026-12-10 구청 메인(yt.suwon.go.kr) 메뉴 링크에서 직접 추출
#   (12-03 보고서의 dong_nm 매핑과 일치: 1 매탄1, 2 매탄2, 3 매탄3,
#   4 매탄4, 5 원천, 6 영통1, 7 영통2, 8 영통3, 9 망포1, 10 망포2,
#   11 광교1, 12 광교2 — 코드 번호는 비순차적).
# (동명, 보드코드, dong_nm)
SUWON_YEONGTONG_DONGS = [
    ("매탄1동", "tbl_bbs_sub080301", 1),
    ("매탄2동", "tbl_bbs_sub090301", 2),
    ("매탄3동", "tbl_bbs_sub100301", 3),
    ("매탄4동", "tbl_bbs_sub110301", 4),
    ("원천동", "tbl_bbs_sub120301", 5),
    ("영통1동", "tbl_bbs_sub140301", 6),
    ("영통2동", "tbl_bbs_sub150301", 7),
    ("영통3동", "tbl_bbs_sub190301", 8),
    ("망포1동", "tbl_bbs_sub200301", 9),
    ("망포2동", "tbl_bbs_sub160301", 10),
    ("광교1동", "tbl_bbs_sub170301", 11),
    ("광교2동", "tbl_bbs_sub180301", 12),
]

# 수원 장안구 '장안소식' 통합 게시판(tbl_bbs_notice) — 작성자(동명) 검색으로 동별 분리.
#   2026-12-10 라이브 검증. 목록 URL:
#   https://jangan.suwon.go.kr/bbsplus/lst.asp?code=tbl_bbs_notice
#   &strSearch_div=writer&strSearch_text=<동명>&bd_gubn=
#   (검색 폼은 GET, lst.asp, hidden code=tbl_bbs_notice, bd_gubn= 빈 값).
#   행 구조는 <td class="num">번호</td> |
#   <td class="subject"><a href="vw.asp?code=tbl_bbs_notice&no=<base64>
#   &page=1">제목</a></td> | <td class="writer">동명</td> | 첨부 |
#   <td class="date">YYYY.MM.DD</td> | 조회수. 10건/페이지.
#   작성자 셀은 동명 뒤에 '..'이 붙는 경우가 있다(예: '정자2동..') — 검색
#   필터 자체가 동별이라 파서에서는 작성자 검사를 하지 않는다.
#   고정 공지 행(토지관리과, 2025.10.23)은 _is_fixed_row으로 제외.
#   목록 제목이 '...'으로 잘림 — 상세 페이지 <div class="view"> 안
#   <div class="title"><h4>전체 제목</h4>에서 채운다(기흥구 패턴).
#   <title>은 '새소식 - 장안구청'으로 고정이므로 쓸 수 없다.
# (동명)
SUWON_JANGAN_DONGS = [
    "파장동", "율천동", "정자1동", "정자2동", "정자3동",
    "영화동", "송죽동", "조원1동", "조원2동", "연무동",
]

# 수원 팔달구 '우리동 소식' — 동별 bbsplus 보드(tbl_bbs_sub200510 + bd_gubn).
#   2026-12-10 라이브 검증. bd_gubn ↔ 동 매핑은 목록 페이지 <title>로 직접
#   확인했다(11 매교, 12 매산, 13 고등, 14 화서1, 15 화서2, 16 지동,
#   17 우만1, 18 우만2, 19 인계, 20 행궁 — 1~10·22~30은 오류 페이지,
#   21은 1회 RemoteDisconnected). 목록 URL:
#   https://paldal.suwon.go.kr/bbsplus/list.asp?code=tbl_bbs_sub200510
#   &bd_gubn=<N>&mnuflag=. 15건/페이지. 상세 URL:
#   /bbsplus/view.asp?code=tbl_bbs_sub200510&no=<base64>&page=1&menuid=
#   &dong_gubn=&mnuflag=&bd_gubn=<N>. 목록 제목이 '...'으로 잘림 — 상세
#   페이지 <title> 마지막 " > " 뒤가 전체 제목이다(영통구 패턴).
#   목록·상세 가져오기가 간헐적으로 끊기므로(상세 1회 000 실측) 재시도한다.
# (동명, bd_gubn)
SUWON_PALDAL_DONGS = [
    ("행궁동", 20),
    ("매교동", 11),
    ("매산동", 12),
    ("고등동", 13),
    ("화서1동", 14),
    ("화서2동", 15),
    ("지동", 16),
    ("우만1동", 17),
    ("우만2동", 18),
    ("인계동", 19),
]

# 인천 미추홀구 동네소식 — 공용 board_78 + dept_sq 필터, 21개 동.
#   2026-12-03 라이브 검증(표본 3개 동 직접 확인, 최신 글 12-01~12-03).
#   목록 URL: https://www.michuhol.go.kr/dongoffice/board/list.do
#   ?board_code=board_78&dept_sq=<NNN>. dept_sq 누락 시 기본 동 목록이
#   나오므로 파라미터 필수. 표(번호|제목|첨부|담당부서|작성일 YYYY-MM-DD|
#   조회수), 10건/페이지. 상세 URL:
#   /dongoffice/board/view.do?sq=<N>&board_code=board_78&dept_sq=<NNN>
#   &search=<base64 JSON {"dept_sq":"<NNN>","board_code":"board_78"}>.
#   구청 공통글은 sq가 동을 가로지르는 공유 키라 sq 기준 중복 제거가 통함.
#   주의: 2026-12-10 수집 시점 www.michuhol.go.kr이 빈 응답(HTTP 000)이라
#   라이브 확인이 안 됐다. 파서는 12-03 보고서 기준으로 연결한다.
# (동명, dept_sq)
MICHUHOL_DONGS = [
    ("숭의1.3동", 287),
    ("숭의2동", 288),
    ("숭의4동", 289),
    ("용현2동", 290),
    ("용현3동", 291),
    ("용현5동", 292),
    ("학익1동", 293),
    ("도화1동", 294),
    ("도화2.3동", 295),
    ("주안1동", 296),
    ("주안2동", 297),
    ("주안3동", 298),
    ("주안4동", 299),
    ("주안5동", 300),
    ("주안6동", 301),
    ("주안7동", 302),
    ("주안8동", 303),
    ("관교동", 304),
    ("문학동", 305),
    ("용현1.4동", 313),
    ("학익2동", 314),
]

# 인천 서해구 동소식 — bbsMsgList.do + bcd=dongnotice, 16개 동.
#   2026-12-03 라이브 검증(표본 3개 동 직접 확인, 최신 글 12-01~12-02).
#   목록 URL: https://www.seohae.go.kr/open_content/dong/bbs/bbsMsgList.do
#   ?cate1=<동코드>&bcd=dongnotice&dong=<동코드>&pgno=1. 표(번호/[공지]|
#   제목|첨부|담당부서|작성일 YYYY.MM.DD|조회수), 10건/페이지.
#   상세 URL: /open_content/dong/bbs/bbsMsgDetail.do?msg_seq=<N>
#   &cate1=<동코드>&bcd=dongnotice&dong=<동코드>&pgno=1.
#   주의: 목록 상단 최대 5행이 [공지] 고정글이라 첫 행 날짜가 최신 글이
#   아니다 — [공지]행은 제외하고 1~2페이지를 합쳐 상위 10건을 채운다.
# (동명, 동코드)
SEOHAE_DONGS = [
    ("청라1동", "cheongna1"),
    ("청라2동", "cheongna2"),
    ("청라3동", "cheongna3"),
    ("가정1동", "gajeong1"),
    ("가정2동", "gajeong2"),
    ("가정3동", "gajeong3"),
    ("가좌1동", "gajwa1"),
    ("가좌2동", "gajwa2"),
    ("가좌3동", "gajwa3"),
    ("가좌4동", "gajwa4"),
    ("검암경서동", "gumam"),
    ("석남1동", "seoknam1"),
    ("석남2동", "seoknam2"),
    ("석남3동", "seoknam3"),
    ("신현원창동", "sinhyeon"),
    ("연희동", "yoenhi"),
]

# 용인 기흥구 우리동 소식 — 동별 dong_XX03.asp, 15개 동.
#   2026-12-03 라이브 검증(전수). 목록 URL:
#   https://www.giheunggu.go.kr/_lmth/06_dong/dong_XX03.asp (XX=01~15).
#   10건/페이지, 작성자=해당 동만. 상세 URL:
#   dong_XX03.asp?mode=view&board_idx=<base64>&page=1 (board_idx는 숫자 ID의
#   base64, HTML 주석에 평문 ID도 있음). 날짜 YYYY-MM-DD.
#   주의: 동별 페이지가 간헐적으로 548바이트 오류 페이지("일시적인 오류가
#   발생하였습니다")를 반환한다 — 재시도 로직 필수.
# (동명, 동코드 XX)
YONGIN_GIHEUNG_DONGS = [
    ("신갈동", "01"),
    ("영덕1동", "02"),
    ("구갈동", "03"),
    ("상갈동", "04"),
    ("기흥동", "05"),
    ("서농동", "06"),
    ("구성동", "07"),
    ("마북동", "08"),
    ("동백2동", "09"),
    ("상하동", "10"),
    ("보정동", "11"),
    ("영덕2동", "12"),
    ("보라동", "13"),
    ("동백1동", "14"),
    ("동백3동", "15"),
]

# 용인 수지구 동소식 — 동별 06centerXX03.asp, 11개 동. EUC-KR.
#   2026-12-03 라이브 검증(전수). 목록 URL:
#   https://www.sujigu.go.kr/lmth/06centerXX03.asp (XX=01~11).
#   15건/페이지, 작성자(동) 열로 분리. 상세 URL:
#   06centerXX03.asp?no=<base64>&page=1&block=1 (no=는 숫자 뒤 공백 1개를
#   포함한 base64, 예: '42568 ' → NDI1Njgg — href 그대로 쓸 것).
#   날짜 YYYY.MM.DD. 주의: (1) 풍덕천1동 페이지만 15건 중 8건만 자가 글이고
#   7건이 타동 글 — 작성자 열 필터 필수. (2) 2025-03-20 고정 공지
#   ('기관추천 장애인 특별공급 안내 (모바일 알림신청 가능)') 제외.
#   (3) 제목 끝 '새글' 배지 제거. (4) 인코딩 EUC-KR — _fetch_euckr 경유.
# (동명, 동코드 XX)
YONGIN_SUJI_DONGS = [
    ("풍덕천1동", "01"),
    ("풍덕천2동", "02"),
    ("신봉동", "03"),
    ("죽전1동", "04"),
    ("죽전2동", "05"),
    ("동천동", "06"),
    ("상현1동", "07"),
    ("상현2동", "08"),
    ("성복동", "09"),
    ("죽전3동", "10"),
    ("상현3동", "11"),
]

# 수지구 고정 공지(2025-03-20, 통합 보드·상현1동 페이지 최상단) 제목.
SUJI_FIXED_TITLE = "기관추천 장애인 특별공급 안내 (모바일 알림신청 가능)"


# ---------------------------------------------------------------- v0.15
# 고양시 3개 구: 시청 통합 보드 1개(BD_selectBbsList.do?q_bbsCode=1071).
# (동명, q_clCode) — 2026-12-10 통합 목록 페이지의 fnCtgrySearch 카테고리표에서
# 라이브로 전수 확인(44개 동). 동별 필터 q_clCode로 분리하고 담당부서 셀로 교차 검증.
GOYANG_DEOGYANG_DONGS = [
    ("주교동", "9"), ("원신동", "8"), ("흥도동", "19"), ("성사1동", "5"),
    ("성사2동", "6"), ("효자동", "18"), ("삼송1동", "7"), ("삼송2동", "40"),
    ("창릉동", "10"), ("고양동", "1"), ("관산동", "2"), ("능곡동", "3"),
    ("화정1동", "16"), ("화정2동", "17"), ("행주동", "14"),
    ("행신1동", "11"), ("행신2동", "12"), ("행신3동", "13"),
    ("행신4동", "41"), ("화전동", "15"), ("대덕동", "4"),
]
GOYANG_ILSANDONG_DONGS = [
    ("식사동", "25"), ("중산1동", "29"), ("중산2동", "42"),
    ("정발산동", "28"), ("풍산동", "30"), ("백석1동", "23"),
    ("백석2동", "24"), ("마두1동", "21"), ("마두2동", "22"),
    ("장항1동", "26"), ("장항2동", "27"), ("고봉동", "20"),
]
GOYANG_ILSANSEO_DONGS = [
    ("일산1동", "34"), ("일산2동", "35"), ("일산3동", "36"),
    ("탄현1동", "39"), ("탄현2동", "43"), ("주엽1동", "37"),
    ("주엽2동", "38"), ("대화동", "31"), ("송포동", "33"),
    ("덕이동", "32"), ("가좌동", "44"),
]

# 화성시 16개 동: 통합 보드(BD_selectBbsList.do?q_bbsCode=1048) + q_deptCode 필터.
# (동명, dept_code) — 2026-12-10 통합 목록 페이지의 town_go 메뉴에서 라이브로
# 전수 확인하고 동별 페이지 담당부서 셀로 재검증. 읍 4·면 9는 제외(동만).
HWASEONG_DONGS = [
    ("동탄1동", "57700100000"), ("동탄2동", "57700110000"),
    ("동탄3동", "57700120000"), ("동탄4동", "57700130000"),
    ("동탄5동", "57700140000"), ("동탄6동", "57700150000"),
    ("동탄7동", "57700160000"), ("동탄8동", "57700170000"),
    ("동탄9동", "57700180000"), ("병점1동", "57600090000"),
    ("병점2동", "57600100000"), ("진안동", "57600080000"),
    ("반월동", "57600110000"), ("화산동", "57600120000"),
    ("기배동", "57500120000"), ("새솔동", "57400220000"),
]

# 안산시 25개 동: /common/bbs/selectPageListBbs.do + bbs_code.
# (동명, bbs_code) — 2026-12-10 상록 D0001·단원 D0014 페이지의 메뉴/푸터 링크에서
# 라이브로 전수 확인하고 각 보드 페이지에서 동 이름으로 재확인.
ANSAN_SANGNOK_DONGS = [
    ("일동", "D0001"), ("이동", "D0002"), ("사동", "D0003"),
    ("사이동", "D0004"), ("해양동", "D0005"), ("본오1동", "D0006"),
    ("본오2동", "D0007"), ("본오3동", "D0008"), ("부곡동", "D0009"),
    ("월피동", "D0010"), ("성포동", "D0011"), ("반월동", "D0012"),
    ("안산동", "D0013"),
]
ANSAN_DANWON_DONGS = [
    ("와동", "D0014"), ("고잔동", "D0015"), ("중앙동", "D0016"),
    ("호수동", "D0017"), ("원곡동", "D0018"), ("백운동", "D0019"),
    ("신길동", "D0020"), ("초지동", "D0021"), ("선부1동", "D0022"),
    ("선부2동", "D0023"), ("선부3동", "D0024"), ("대부동", "D0025"),
]

# 평택시 17개 동: /org/board/post/list.do?bcIdx=41 + 동별 mid.
# (동명, mid) — 2026-12-10 신장2동 목록 페이지 네비에서 동 base mid 17개를
# 라이브로 열거하고 각 동 contents 페이지에서 '공지사항' mid를 직접 확인.
# 15개 동은 base+0400이나 고덕1동(0104260300)·고덕2동(0104250800)은 패턴과
# 다름(확인값 그대로 기록). 읍 4·면 5는 제외(동만). 비공개글('N')은 제외.
PYEONGTAEK_DONGS = [
    ("중앙동", "0104100400"), ("서정동", "0104110400"),
    ("송탄동", "0104120400"), ("지산동", "0104130400"),
    ("송북동", "0104140400"), ("신장1동", "0104150400"),
    ("신장2동", "0104160400"), ("신평동", "0104170400"),
    ("원평동", "0104180400"), ("통복동", "0104190400"),
    ("비전1동", "0104200400"), ("비전2동", "0104210400"),
    ("세교동", "0104220400"), ("용이동", "0104230400"),
    ("동삭동", "0104240400"), ("고덕1동", "0104260300"),
    ("고덕2동", "0104250800"),
]

# 부천시 3개 구 37개 동: basicboard/list, 동별 boardtypeid + menuid.
# (동명, boardtypeid, menuid 순번 NN) — 2026-12-10 구청 내비게이션에서
# 라이브로 전수 추출하고 페이지 <title> 동명으로 재검증.
# 원미 boardid=1000492, menuid 1700050NN005001 / 소사 boardid=995445,
# menuid 1710050NN005001 / 오정 boardid=1003213, menuid 1690050NN005001.
BUCHEON_WONMI_DONGS = [
    ("심곡1동", 28114, "02"), ("심곡2동", 28126, "03"),
    ("심곡3동", 28138, "04"), ("원미1동", 28150, "05"),
    ("원미2동", 28162, "06"), ("소사동", 28174, "07"),
    ("역곡1동", 28186, "08"), ("역곡2동", 28198, "09"),
    ("춘의동", 28210, "10"), ("도당동", 28222, "11"),
    ("약대동", 28234, "12"), ("중동", 28246, "13"),
    ("중1동", 28258, "14"), ("중2동", 28270, "15"),
    ("중3동", 28282, "16"), ("중4동", 28294, "17"),
    ("상동", 28306, "18"), ("상1동", 28318, "19"),
    ("상2동", 28330, "20"), ("상3동", 28342, "21"),
]
BUCHEON_SOSA_DONGS = [
    ("심곡본1동", 28364, "02"), ("심곡본동", 28376, "03"),
    ("소사본동", 28388, "04"), ("소사본1동", 28400, "05"),
    ("범박동", 28412, "06"), ("옥길동", 28424, "07"),
    ("괴안동", 28436, "08"), ("역곡3동", 28448, "09"),
    ("송내1동", 28460, "10"), ("송내2동", 28472, "11"),
]
BUCHEON_OJEONG_DONGS = [
    ("성곡동", 28020, "02"), ("원종1동", 28032, "03"),
    ("원종2동", 28044, "04"), ("고강본동", 28056, "05"),
    ("고강1동", 28068, "06"), ("오정동", 28080, "07"),
    ("신흥동", 28092, "08"),
]

# 인천 연수구 15개 동: 동별 서브사이트 .asp 보드 dong/sub/dongnews.asp.
# (동명, dong_idx) — 2026-12-10 연수구청 메인 푸터 '행정복지센터'
# 네비게이션에서 라이브로 전수 확인.
YEONSU_DONGS = [
    ("옥련1동", 17), ("옥련2동", 18), ("선학동", 19), ("연수1동", 20),
    ("연수2동", 21), ("연수3동", 22), ("청학동", 23), ("동춘1동", 24),
    ("동춘2동", 25), ("동춘3동", 26), ("송도1동", 39), ("송도2동", 53),
    ("송도3동", 64), ("송도4동", 70), ("송도5동", 77),
]

# 인천 제물포구 18개 동: JSP notice.jsp + bcd=notice(연안동만 bbsMsgList.do).
# (동명, dong 코드, 패턴) — 2026-12-10 신포동 공지사항 페이지 네비게이션에서
# 라이브로 전수 확인하고 동별로 패턴 직접 검증.
JEMULPO_DONGS = [
    ("신포동", "sinpo", "notice.jsp"), ("연안동", "yeonan", "bbsMsgList.do"),
    ("신흥동", "sinheung", "notice.jsp"), ("도원동", "dowon", "notice.jsp"),
    ("율목동", "yulmok", "notice.jsp"), ("동인천동", "dongincheon", "notice.jsp"),
    ("개항동", "gaehang", "notice.jsp"), ("만석동", "manseok", "notice.jsp"),
    ("화수1·화평동", "hwasu1_hwapyeong", "notice.jsp"),
    ("화수2동", "hwasu2", "notice.jsp"),
    ("송현1·2동", "songhyeon1_2", "notice.jsp"),
    ("송현3동", "songhyeon3", "notice.jsp"),
    ("송림1동", "songnim1", "notice.jsp"),
    ("송림2동", "songnim2", "notice.jsp"),
    ("송림3·5동", "songnim3_5", "notice.jsp"),
    ("송림4동", "songnim4", "notice.jsp"),
    ("송림6동", "songnim6", "notice.jsp"),
    ("금창동", "geumchang", "notice.jsp"),
]

# 인천 영종구 6개 동: pst/list.do + pst_id=dong_tidings.
# (동명, dong_sn) — 2026-12-10 영종동 목록 페이지 네비게이션에서 라이브로 확인.
YEONGJONG_DONGS = [
    ("영종동", 1), ("영종1동", 2), ("영종2동", 3),
    ("운서1동", 4), ("운서2동", 5), ("용유동", 6),
]


def dong_sources():
    srcs = []
    for dong, slug, bbs, key in SEONGDONG_DONGS:
        srcs.append({
            "gu": "서울 성동구", "dong": dong, "slug": slug,
            "region": f"서울 성동구 {dong}", "board": "우리동 소식",
            "kind": "bbs", "bbs_no": bbs, "key": key,
            "list_url": f"https://www.sd.go.kr/{slug}/selectBbsNttList.do?bbsNo={bbs}&key={key}",
            "timeout": 10,
        })
    for dong in SONGPA_DONGS:
        srcs.append({
            "gu": "서울 송파구", "dong": dong,
            "region": f"서울 송파구 {dong}", "board": "송파구 동 소식",
            "kind": "bbs", "bbs_no": 36,
            "list_url": ("https://www.songpa.go.kr/www/selectBbsNttList.do?bbsNo=36&key=2619"
                         f"&searchCtgry={urllib.parse.quote(dong)}"),
            "timeout": 25, "sleep_before": 0.5,
        })
    for dong, office in GANGNAM_DONGS:
        srcs.append({
            "gu": "서울 강남구", "dong": dong, "office": office,
            "region": f"서울 강남구 {dong}", "board": "우리동이야기 새소식",
            "kind": "gangnam",
            "list_url": ("https://www.gangnam.go.kr/center/board/B_000282/list.do"
                         f"?office={office}"),
            "timeout": 25,
        })
    for dong, dept_code in GWANAK_DONGS:
        srcs.append({
            "gu": "서울 관악구", "dong": dong, "dept_code": dept_code,
            "region": f"서울 관악구 {dong}", "board": "우리동소식",
            "kind": "gwanak",
            "list_url": ("https://www.gwanak.go.kr/site/gwanak/ex/bbs/List.do"
                         f"?cbIdx=366&deptCode={dept_code}"),
            "timeout": 25,
        })
    for dong, slug in GANGDONG_DONGS:
        srcs.append({
            "gu": "서울 강동구", "dong": dong, "slug": slug,
            "region": f"서울 강동구 {dong}", "board": "새소식",
            "kind": "gangdong",
            "list_url": (f"https://www.gangdong.go.kr/web/dongrenew/bbs{slug}"
                         f"/news_{slug}"),
            "timeout": 25,
        })
    for dong in DONGDAEMUN_DONGS:
        srcs.append({
            "gu": "서울 동대문구", "dong": dong,
            "region": f"서울 동대문구 {dong}", "board": "동주민센터 공지사항",
            "kind": "bbs", "bbs_no": DONGDAEMUN_BBS_NO, "key": DONGDAEMUN_KEY,
            "list_url": ("https://www.ddm.go.kr/www/selectBbsNttList.do?bbsNo=72&key=390"
                         f"&searchCtgry={urllib.parse.quote(dong)}"),
            "timeout": 25, "sleep_before": 0.5,
        })
    for dong in SEONGBUK_DONGS:
        srcs.append({
            "gu": "서울 성북구", "dong": dong,
            "region": f"서울 성북구 {dong}", "board": "우리 동 소식",
            "kind": "bbs", "bbs_no": SEONGBUK_BBS_NO, "key": SEONGBUK_KEY,
            "list_url": ("https://sb.go.kr/www/selectBbsNttList.do?key=6171&bbsNo=90"
                         f"&searchCtgry={urllib.parse.quote(dong)}"),
            "timeout": 25, "sleep_before": 0.5,
        })
    for dong in EUNPYEONG_DONGS:
        srcs.append({
            "gu": "서울 은평구", "dong": dong,
            "region": f"서울 은평구 {dong}", "board": "동주민센터 공지사항",
            "kind": "bbs", "bbs_no": EUNPYEONG_BBS_NO, "key": EUNPYEONG_KEY,
            # 호스트 주의: www 없음(ep.go.kr). www.ep.go.kr은 417.
            "list_url": ("https://ep.go.kr/www/selectBbsNttList.do?key=745&bbsNo=43"
                         f"&searchCtgry={urllib.parse.quote(dong)}"),
            "timeout": 60, "sleep_before": 0.8, "retries": 3,
        })
    for dong, bbs_no, key in YEONGDEUNGPO_DONGS:
        srcs.append({
            "gu": "서울 영등포구", "dong": dong,
            "region": f"서울 영등포구 {dong}", "board": "우리동소식",
            "kind": "bbs", "bbs_no": bbs_no, "key": key,
            "list_url": ("https://www.ydp.go.kr/www/selectBbsNttList.do"
                         f"?bbsNo={bbs_no}&key={key}"),
            "timeout": 25, "sleep_before": 0.5,
        })
    for dong, key, sub_key, dong_code in GURO_DONGS:
        srcs.append({
            "gu": "서울 구로구", "dong": dong, "dong_cd": dong_code,
            "sub_key": sub_key,
            "region": f"서울 구로구 {dong}", "board": "우리동 소식",
            "kind": "bbs", "bbs_no": GURO_BBS_NO, "key": key,
            "list_url": ("https://www.guro.go.kr/www/selectBbsNttList.do?bbsNo=794"
                         f"&key={key}&searchCtgry={urllib.parse.quote(dong)}"),
            "timeout": 25, "sleep_before": 0.5,
        })
    for dong, contents_key, key, dept_code, _golmok_key in GEUMCHEON_DONGS:
        srcs.append({
            "gu": "서울 금천구", "dong": dong,
            "region": f"서울 금천구 {dong}", "board": "공지사항",
            "kind": "bbs", "bbs_no": GEUMCHEON_BBS_NO, "key": key,
            "dept_code": dept_code, "contents_key": contents_key,
            "list_url": ("https://www.geumcheon.go.kr/portal/selectBbsNttList.do"
                         f"?bbsNo=4&key={key}&searchDeptCode={dept_code}"),
            "timeout": 25, "sleep_before": 0.5,
        })
    for dong, slug, cmsid in JUNGGU_DONGS:
        srcs.append({
            "gu": "서울 중구", "dong": dong, "slug": slug, "cmsid": cmsid,
            "region": f"서울 중구 {dong}", "board": "우리동 소식",
            "kind": "junggu",
            "list_url": (f"https://www.junggu.seoul.kr/dong/{slug}/content.do"
                         f"?cmsid={cmsid}"),
            "timeout": 25,
        })
    for dong, menu_no, dong_cd in JUNGNANG_DONGS:
        srcs.append({
            "gu": "서울 중랑구", "dong": dong, "dong_cd": dong_cd,
            "menu_no": menu_no,
            "region": f"서울 중랑구 {dong}", "board": "우리동소식",
            "kind": "jungnang",
            "list_url": ("https://www.jungnang.go.kr/dong/bbs/list/B0000262.do"
                         f"?menuNo={menu_no}&dong={dong_cd}"),
            "timeout": 25,
        })
    for dong, gs_code, stdg in GANGSEO_DONGS:
        srcs.append({
            "gu": "서울 강서구", "dong": dong, "gs_code": gs_code,
            "stdg": stdg,
            "region": f"서울 강서구 {dong}", "board": "우리동 소식",
            "kind": "gangseo",
            "list_url": (f"https://www.gangseo.seoul.kr/{gs_code}"
                         f"?srchStdg={stdg}"),
            "timeout": 25,
        })
    for dong, dept in JONGNO_DONGS:
        srcs.append({
            "gu": "서울 종로구", "dong": dong, "dept": dept,
            "region": f"서울 종로구 {dong}", "board": "동주민센터소식",
            "kind": "jongno_dong",
            "list_url": JONGNO_DONG_LIST_URL,
            "timeout": 25,
        })
    return srcs


CATEGORIES = [
    ("urgent", ["단수", "정전", "공사", "통제", "긴급", "재난", "한파"]),
    ("welfare", ["복지", "지원", "부모급여", "돌봄", "바우처", "신청"]),
    ("event", ["행사", "축제", "장터", "공연", "전시", "강좌", "페스티벌"]),
    ("work", ["공사", "교통", "도로", "주차", "재개발", "건축"]),
    ("life", ["생활", "청소", "쓰레기", "폐기물", "민원", "안전"]),
]


def classify(title: str) -> str:
    for cat, words in CATEGORIES:
        if any(w in title for w in words):
            return cat
    return "life"


def parse_date(raw: str) -> str:
    """RSS 날짜를 YYYY-MM-DD로. 지역마다 형식이 달라서 여러 형식을 시도한다.
    예: 'Wed, 18 Nov 2026 01:06:54 GMT', '2026-11-18', '2026.11.18',
    '2026-11-18 13:23:10', 'Tue Nov 17 17:25:06 KST 2026',
    '수, 18 11월 2026 14:00:03 +0900', '2026년11월18일'"""
    raw = (raw or "").strip()
    if not raw:
        return ""
    m = re.search(r"(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일", raw)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    # 한국어 날짜: '수, 18 11월 2026 ...' -> '18 11 2026'으로 정리
    cleaned = re.sub(r"^[월화수목금토일],\s*", "", raw)
    cleaned = re.sub(r"(\d{1,2})월", r"\1", cleaned)
    cleaned = cleaned.replace("KST", "").strip()
    for candidate in (cleaned, raw):
        try:
            dt = parsedate_to_datetime(candidate)
            if dt is not None:
                return dt.astimezone(KST).strftime("%Y-%m-%d")
        except Exception:
            pass
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y.%m.%d", "%Y/%m/%d"):
        try:
            return datetime.strptime(cleaned[:19], fmt).strftime("%Y-%m-%d")
        except Exception:
            pass
    m = re.search(r"(\d{4})[-./](\d{1,2})[-./](\d{1,2})", cleaned)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    # 한국어식 '18 11 2026' (일 월 연) 순서: '수, 18 11월 2026 ...'에서 온다.
    m = re.search(r"(\d{1,2})\s+(\d{1,2})\s+(\d{4})", cleaned)
    if m:
        return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    return raw[:10]


def _item_text(item, tag):
    el = item.find(tag)
    if el is not None and (el.text or "").strip():
        return el.text.strip()
    # dc:date 같은 네임스페이스 태그
    for child in item:
        if child.tag.endswith("}" + tag) and (child.text or "").strip():
            return child.text.strip()
    return ""


def parse_rss(raw: bytes, board: str, region: str):
    root = ET.fromstring(raw)
    notices = []
    for item in root.iter("item"):
        title = _item_text(item, "title")
        if not title:
            continue
        link = _item_text(item, "link")
        if not link:
            # <link href="..."/> 형태
            link_el = item.find("link")
            if link_el is not None:
                link = link_el.get("href", "")
        pub = _item_text(item, "pubDate") or _item_text(item, "date")
        notices.append({
            "title": title,
            "category": classify(title),
            "date": parse_date(pub),
            "region": region,
            "source": board,
            "url": link,
        })
    return notices


def fetch_one(feed):
    req = urllib.request.Request(
        feed["rss"],
        headers={
            "User-Agent": "Mozilla/5.0 (udong/0.5)",
            "Accept": "application/rss+xml, application/xml, text/xml, */*",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read()
    except Exception as e:
        return [], {"region": feed["region"], "source": feed["board"],
                    "status": f"fetch_failed:{type(e).__name__}", "url": feed["rss"],
                    "note": "직접 가져오기가 실패했다. 기존 소식을 유지한다."}
    try:
        notices = parse_rss(raw, feed["board"], feed["region"])
    except Exception as e:
        return [], {"region": feed["region"], "source": feed["board"],
                    "status": f"parse_failed:{type(e).__name__}", "url": feed["rss"]}
    return notices, {"region": feed["region"], "source": feed["board"],
                     "status": "ok", "url": feed["rss"], "count": len(notices)}


def fetch_rss():
    req = urllib.request.Request(
        RSS_URL,
        headers={
            "User-Agent": "Mozilla/5.0 (udong/0.5)",
            "Accept": "application/rss+xml, application/xml, text/xml, */*",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read()
    except Exception as e:
        return [], {"source": "seongdong_rss", "status": f"fetch_failed:{type(e).__name__}", "url": RSS_URL,
                    "note": "이 서버에서 직접 가져오기가 끊겼다. 브라우저로는 읽힌다. 기존 소식을 유지한다."}
    try:
        notices = parse_rss(raw, "성동구청 새소식", "서울 성동구")
    except Exception as e:
        return [], {"source": "seongdong_rss", "status": f"parse_failed:{type(e).__name__}", "url": RSS_URL}
    return notices, {"source": "seongdong_rss", "status": "ok", "url": RSS_URL, "count": len(notices)}


# ---------------------------------------------------------------------------
# 목록 HTML 파싱 (v0.5)
# ---------------------------------------------------------------------------

def fetch_html(url: str, timeout: int = 25):
    """목록 페이지를 가져와 디코드된 HTML 텍스트를 돌려준다.
    실패하면 (None, 상태문자열)을 돌려준다."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            ctype = resp.headers.get_content_charset() or ""
    except Exception as e:
        return None, f"fetch_failed:{type(e).__name__}"
    charset = ctype or "utf-8"
    try:
        text = raw.decode(charset, errors="replace")
    except Exception:
        text = raw.decode("utf-8", errors="replace")
    m = re.search(r'<meta[^>]*charset=["\']?([A-Za-z0-9_-]+)', text, re.I)
    if m and m.group(1).lower() not in ("utf-8", charset.lower()):
        try:
            text = raw.decode(m.group(1), errors="replace")
        except Exception:
            pass
    return text, "ok"


def _strip_tags(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html_lib.unescape(s)).strip()


def _clean_title(t: str) -> str:
    t = _strip_tags(t)
    # 제목 뒤에 붙는 새글/핫이슈/NEW 배지 제거
    t = re.sub(r"\s*(새\s?글|핫이슈|NEW)\s*$", "", t, flags=re.I)
    return t.strip()


def _tr_rows(html_text: str):
    return re.findall(r"<tr[^>]*>(.*?)</tr>", html_text, re.S | re.I)


def _td_cells(row: str):
    return re.findall(r"<td[^>]*>(.*?)</td>", row, re.S | re.I)


def _is_fixed_row(row: str) -> bool:
    """상단 고정 공지 행인지. 고정글은 일반글과 중복되거나 날짜순이 아니라서 제외한다."""
    if re.search(r"p-notice", row):
        return True
    cells = _td_cells(row)
    if cells and _strip_tags(cells[0]) in ("공지", ""):
        return True
    return False


_DATE_FULL = re.compile(r"^(\d{4})[-./](\d{1,2})[-./](\d{1,2})(\([^)]*\))?$")
_DATE_KO = re.compile(r"^(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일$")


def _norm_date_cell(text: str) -> str:
    text = (text or "").strip()
    m = _DATE_FULL.match(text)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    m = _DATE_KO.match(text)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    return ""


def _extract_date(row_html: str, cells=None) -> str:
    """행에서 날짜를 찾아 YYYY-MM-DD로. 셀 전체가 날짜 형식인 셀만 작성일로 취한다.
    제목 안에 날짜가 들어 있어도(예: '현장구청장실(2026.10.13)...') 작성일로 오인하지 않는다.
    셀 목록이 없으면(대전 동구 <li>형) 제목 링크를 뺀 나머지 텍스트에서 날짜를 찾는다."""
    if cells:
        for c in cells:
            d = _norm_date_cell(_strip_tags(c))
            if d:
                return d
        return ""
    t = _strip_tags(re.sub(r"<a[^>]*>.*?</a>", " ", row_html, flags=re.S | re.I))
    m = re.search(r"(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일", t)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    m = re.search(r"(\d{4})[-./](\d{1,2})[-./](\d{1,2})", t)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    return ""


def _notice(region, board, title, date, url):
    return {"title": title, "category": classify(title), "date": date,
            "region": region, "source": board, "url": url}


def parse_bbs_list(html_text: str, src: dict):
    """selectBbsNttList.do 계열. 제목 <a>의 href에 bbsNo와 nttNo가 있다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(r'<a[^>]*href="([^"]*selectBbsNttView\.do[^"]*)"[^>]*>(.*?)</a>',
                      row, re.S | re.I)
        if not m:
            continue
        href, atitle = m.group(1), m.group(2)
        bbs = re.search(r"bbsNo=(\d+)", href)
        if not bbs or bbs.group(1) != str(src["bbs_no"]):
            continue
        ntt = re.search(r"nttNo=(\d+)", href)
        if not ntt or ntt.group(1) in seen:
            continue
        seen.add(ntt.group(1))
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = urllib.parse.urljoin(src["list_url"], html_lib.unescape(href))
        notices.append(_notice(src["region"], src["board"], title, date, url))
    return notices[:10]


def parse_sejong(html_text: str, src: dict):
    """세종시. 제목 <a>의 href에 불투명 nttId가 있다. href를 그대로 쓴다.
    jsessionid가 붙은 두 번째 view.do 링크는 제목 링크가 아니므로 제외한다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        anchors = re.findall(r'<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', row, re.S | re.I)
        pick = None
        for href, atitle in anchors:
            if "view.do" in href and "nttId=" in href and "jsessionid" not in href:
                pick = (href, atitle)
                break
        if not pick:
            continue
        href, atitle = pick
        m = re.search(r"nttId=([A-Za-z0-9]+)", href)
        if not m or m.group(1) in seen:
            continue
        seen.add(m.group(1))
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = urllib.parse.urljoin(src["list_url"], html_lib.unescape(href))
        notices.append(_notice(src["region"], src["board"], title, date, url))
    return notices[:10]


def parse_donggu(html_text: str, src: dict):
    """대전 동구. 제목 <a>의 href는 '#'이고 onclick article.view('<seq>')로 이동한다.
    사이트 JS에서 확인한 패턴으로 상세 URL을 구성한다."""
    notices, seen = [], set()
    for li in re.findall(r"<li[^>]*>(.*?)</li>", html_text, re.S | re.I):
        if re.search(r"\[\s*공지\s*\]", li):
            continue
        m = re.search(r"article\.view\('(\d+)'\)", li)
        if not m or m.group(1) in seen:
            continue
        seen.add(m.group(1))
        am = re.search(r"<a[^>]*>(.*?)</a>", li, re.S)
        title = _clean_title(am.group(1)) if am else ""
        if not title:
            continue
        date = _extract_date(li)
        url = f"https://donggu.go.kr/dg/kor/article/newsNotice/{m.group(1)}"
        notices.append(_notice(src["region"], src["board"], title, date, url))
    return notices[:10]


def parse_paju(html_text: str, src: dict):
    """파주시. 제목 링크는 javascript:void(0)이고 onclick jsView('2001', '<seq>', ...)로 이동한다.
    사이트 JS(board.js)에서 확인한 패턴으로 상세 URL을 구성한다.
    주의: 공지 1건이 바깥 <li> 안에 안쪽 <li>(날짜 등)를 포함하므로, <li> 단위로
    자르지 않고 jsView 위치를 기준으로 제목과 날짜를 찾는다."""
    notices, seen = [], set()
    pat = re.compile(r"jsView\('2001',\s*'(\d+)'[^>]*>\s*<strong class=\"subject\">(.*?)</strong>",
                     re.S)
    for m in pat.finditer(html_text):
        seq, raw_title = m.group(1), m.group(2)
        if seq in seen:
            continue
        seen.add(seq)
        raw_title = re.sub(r'<span class="category">.*?</span>', "", raw_title, flags=re.S)
        raw_title = re.sub(r'<i class="ico-new">.*?</i>', "", raw_title, flags=re.S)
        title = _clean_title(raw_title)
        if not title:
            continue
        # 날짜: 이 항목 앞쪽에서 가장 가까운 <li>YYYY/MM/DD</li> (머리말의 등록일)
        before = html_text[max(0, m.start() - 1200):m.start()]
        dm = None
        for dm in re.finditer(r"<li>\s*(\d{4})/(\d{1,2})/(\d{1,2})\s*</li>", before):
            pass
        date = ""
        if dm:
            date = f"{dm.group(1)}-{int(dm.group(2)):02d}-{int(dm.group(3)):02d}"
        url = f"https://www.paju.go.kr/user/plan_news/board/BD_board.view.do?bbsCd=2001&seq={seq}"
        notices.append(_notice(src["region"], src["board"], title, date, url))
    return notices[:10]


def parse_icheon(html_text: str, src: dict):
    """이천시. 제목 <a>에 data-req-get-p-idx가 있다. 상세는 GET view.do?idx=... 로 열린다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(r'data-req-get-p-idx="(\d+)"', row)
        if not m or m.group(1) in seen:
            continue
        seen.add(m.group(1))
        am = re.search(r'<a[^>]*data-req-get-p-idx="\d+"[^>]*>(.*?)</a>', row, re.S)
        title = _clean_title(am.group(1)) if am else ""
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = f"https://www.icheon.go.kr/portal/board/post/view.do?bcIdx=698&mid=0401010000&idx={m.group(1)}"
        notices.append(_notice(src["region"], src["board"], title, date, url))
    return notices[:10]


def parse_jongno(html_text: str, src: dict):
    """종로구. 제목 링크는 javascript:viewMove('<nttId>')이다.
    페이지 내 JS(viewMove)에서 확인한 패턴으로 상세 URL을 구성한다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(r"viewMove\('(\d+)'\)", row)
        if not m or m.group(1) in seen:
            continue
        seen.add(m.group(1))
        am = re.search(r"<a[^>]*viewMove[^>]*>(.*?)</a>", row, re.S)
        title = _clean_title(am.group(1)) if am else ""
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = ("https://jongno.go.kr/portal/bbs/selectBoardArticle.do"
               f"?bbsId=BBSMSTR_000000000201&menuNo=1752&menuId=1752&nttId={m.group(1)}")
        notices.append(_notice(src["region"], src["board"], title, date, url))
    return notices[:10]


def _norm_jongno_dept(name: str) -> str:
    """종로구 담당부서 표기 정규화: 공백 제거, '.'·'ㆍ'를 '·'로 통일.
    '종로1.2.3.4가동' → '종로1·2·3·4가동', '종로1ㆍ2ㆍ3ㆍ4가동'도 같다."""
    n = re.sub(r"\s+", "", name or "")
    return n.replace(".", "·").replace("ㆍ", "·")


# 담당부서 표기(정규화) -> 동명. 담당부서 표기와 공식 동명이 다른 동
# (창신제1동→창신1동 등)은 양쪽 표기 모두 키로 넣어, 담당부서 열이 어느
# 쪽 표기로 나와도 매칭된다.
JONGNO_DEPT_TO_DONG = {}
for _dong, _dept in JONGNO_DONGS:
    JONGNO_DEPT_TO_DONG[_norm_jongno_dept(_dept)] = _dong
    JONGNO_DEPT_TO_DONG[_norm_jongno_dept(_dong)] = _dong


def parse_jongno_dong(html_text: str, src: dict):
    """종로구 동주민센터소식(BBSMSTR_000000000911, menuNo=400222) — 통합 게시판 1개.
    2026-11-23 라이브 브라우저 실측 기준. 행 구조는 번호 | 제목 | 구분(공지/행사) |
    첨부파일 | 담당부서 | 등록일(YYYY년MM월DD일) | 조회수. 제목 링크는
    javascript:viewMove('<nttId>')이고 상세 URL은 selectBoardArticle.do
    ?bbsId=BBSMSTR_000000000911&menuNo=400222&menuId=400222&nttId=<nttId> 이다.
    목록 번호는 nttId가 아니므로 식별자로 쓰지 않는다(31063번 = nttId 258245).

    한계 (실측 HTML 미확보 — 라이브 HTML 확인 뒤 검증 필요):
    - 담당부서 열의 <td> 위치는 화면으로 읽은 행 구조(5번째 열) 기준이다.
      실측 HTML의 열 순서가 다를 수 있어, 문서상 위치(cells[4])를 먼저 보고
      안 맞으면 모든 셀을 스캔해 담당부서 표기와 일치하는 셀을 찾는다.
    - 페이지 이동은 javascript:fn_egov_link_page(N) 폼 전송 방식이라 URL
      파라미터로 페이지를 넘길 수 없고, 숨은 폼 필드명(pageIndex 등)은
      페이지에서 직접 확인하지 못했다. 그래서 노원구 fetch_nowon형 URL 기반
      페이지 순회는 구현하지 않았다. 동별 소스는 목록 URL 1개 + 이 파서의
      담당부서 필터로 동작한다(1페이지 20행 범위 내의 해당 동 글만 잡힌다).
    - 목록에 담당부서 검색(검색조건 '담당부서' + 동 표기, 부분일치)이 있으나
      검색 파라미터명도 페이지 소스에서 확인하지 못해 검색 URL을 만들지 않았다.
    - 이 서버 직접 가져오기는 빈 응답으로 차단돼(curl 52 Empty reply,
      2026-11-23 확인) 브라우저 경유로 채운다. 검증 전에는 fragment 데이터가 우선이다.
    이름 주의: 구청 공지 게시판(bbsId=BBSMSTR_000000000201, menuNo=1752)용
    parse_jongno와는 별개 함수이다. "jongno" kind는 구청 공지 파서가 이미
    쓰고 있어(LIST_SOURCES 211행) 동 파서는 kind "jongno_dong"으로 등록한다."""
    notices, seen = [], set()
    want_dong = src["dong"]
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        # 번호가 <th scope="row">에 있는 경우(중랑구형) 고정글도 본다.
        th = re.search(r"<th[^>]*>(.*?)</th>", row, re.S | re.I)
        if th and _strip_tags(th.group(1)) in ("공지", ""):
            continue
        m = re.search(r"viewMove\('(\d+)'\)", row)
        if not m:
            continue
        ntt_id = m.group(1)
        if ntt_id in seen:
            continue
        seen.add(ntt_id)
        cells = _td_cells(row)
        # 담당부서 열: 문서상 위치(cells[4])를 먼저 보고, 안 맞으면 전 셀 스캔.
        row_dong = ""
        if len(cells) > 4:
            row_dong = JONGNO_DEPT_TO_DONG.get(
                _norm_jongno_dept(_strip_tags(cells[4])), "")
        if not row_dong:
            for c in cells:
                row_dong = JONGNO_DEPT_TO_DONG.get(
                    _norm_jongno_dept(_strip_tags(c)), "")
                if row_dong:
                    break
        if row_dong != want_dong:
            continue
        am = re.search(r"<a[^>]*viewMove[^>]*>(.*?)</a>", row, re.S)
        title = _clean_title(am.group(1)) if am else ""
        if not title:
            continue
        date = _extract_date(row, cells)
        url = ("https://www.jongno.go.kr/portal/bbs/selectBoardArticle.do"
               f"?bbsId={JONGNO_DONG_BBS_ID}&menuNo={JONGNO_DONG_MENU_NO}"
               f"&menuId={JONGNO_DONG_MENU_NO}&nttId={ntt_id}")
        notices.append(_notice(src["region"], src["board"], title, date, url))
    return notices[:10]


def parse_mapo(html_text: str, src: dict):
    """마포구. 제목 <a>의 href가 /site/main/board/notice/<숫자> 형태이다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(r'<a[^>]*href="(/site/main/board/notice/\d+\?[^"]*)"[^>]*>(.*?)</a>',
                      row, re.S | re.I)
        if not m:
            continue
        href, atitle = m.group(1), m.group(2)
        num = re.search(r"/notice/(\d+)", href)
        if not num or num.group(1) in seen:
            continue
        seen.add(num.group(1))
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = urllib.parse.urljoin(src["list_url"], html_lib.unescape(href))
        notices.append(_notice(src["region"], src["board"], title, date, url))
    return notices[:10]


def parse_gangnam(html_text: str, src: dict):
    """강남구 동별 센터 게시판(B_000282). 제목 <a>의 href에 게시글 id가 있다.
    목록 1페이지에 최신 10개가 있다. 작성일은 행의 날짜 셀에서 읽는다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(r'<a[^>]*href="(/center/board/B_000282/(\d+)/view\.do\?[^"]*)"[^>]*>(.*?)</a>',
                      row, re.S | re.I)
        if not m:
            continue
        href, num, atitle = m.group(1), m.group(2), m.group(3)
        if num in seen:
            continue
        seen.add(num)
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = urllib.parse.urljoin(src["list_url"], html_lib.unescape(href))
        notices.append(_notice(src["region"], src["board"], title, date, url))
    return notices[:10]


def parse_junggu_dong_list(html_text: str, src: dict):
    """중구 동별 CMS 게시판(content.do?cmsid, '우리동 소식').
    목록 1페이지에 최신 10개가 있다. 담당부서 셀은 동 이름 자체라 동별 필터가 필요 없다.
    상세 URL 패턴(content.do?cmsid=<id>&mode=view&cid=<cid>)은 실링크로 확인됐으나,
    cid 추출 정규식은 실측 HTML 미검증이다. cid를 읽지 못하면 목록 URL로 기록한다
    (url_kind="list" — 성동구 방식). 회현동·광희동은 게시판 번호가 재구성됐을
    가능성이 있어 번호가 아닌 cid(또는 제목+날짜)로 중복 판정한다."""
    notices, seen = [], set()
    cmsid = str(src["cmsid"])
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(
            r'<a[^>]*href="[^"]*content\.do\?cmsid=' + re.escape(cmsid) +
            r'(?:&amp;|&)mode=view(?:&amp;|&)cid=(\d+)[^"]*"[^>]*>(.*?)</a>',
            row, re.S | re.I)
        title = ""
        url = src["list_url"]
        url_kind = "list"
        if m:
            cid, atitle = m.group(1), m.group(2)
            if cid in seen:
                continue
            seen.add(cid)
            title = _clean_title(atitle)
            url = (f"https://www.junggu.seoul.kr/dong/{src['slug']}/content.do"
                   f"?cmsid={cmsid}&mode=view&cid={cid}")
            url_kind = "detail"
        else:
            # href에 cid가 없으면 제목 셀 텍스트만으로 기록한다.
            cells = _td_cells(row)
            if len(cells) < 2:
                continue
            title = _clean_title(cells[1])
            key = (title, _extract_date(row, cells))
            if key in seen:
                continue
            seen.add(key)
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = url_kind
        notices.append(item)
    return notices[:10]


def parse_jungnang(html_text: str, src: dict):
    """중랑구 동별 '우리동소식'(B0000262).
    목록 1페이지에 최신 10개가 있다. 행 구조는 번호 | 제목(td.tit 안 <a>) |
    담당부서 | 파일 | 등록일(YYYY-MM-DD) | 조회수.
    상세 링크는 /dong/bbs/view/B0000262/<id>.do?menuNo=…&dong=… 형태이고
    id가 있으면 상세 URL을 쓰고(url_kind="detail"), 없으면 목록 URL로 기록한다
    (url_kind="list" — 중구 방식). (제목, 날짜)로 중복 판정한다.
    2026-11-21 라이브 브라우저 실측(최신 글 등록일 2026-11-20 포함)."""
    notices, seen = [], set()
    menu_no = str(src["menu_no"])
    dong_cd = str(src["dong_cd"])
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        # 중랑구 행은 번호가 <th scope="row">에 있다. 고정글은 번호 셀에
        # '공지'가 들어가는데 _td_cells에는 잡히지 않으니 <th>도 본다.
        th = re.search(r"<th[^>]*>(.*?)</th>", row, re.S | re.I)
        if th and _strip_tags(th.group(1)) in ("공지", ""):
            continue
        m = re.search(r"/dong/bbs/view/B0000262/(\d+)\.do", row)
        title = ""
        url = src["list_url"]
        url_kind = "list"
        if m:
            am = re.search(
                r'<a[^>]*view/B0000262/\d+\.do[^>]*>(.*?)</a>', row, re.S | re.I)
            title = _clean_title(am.group(1)) if am else ""
            if title:
                url = (f"https://www.jungnang.go.kr/dong/bbs/view/B0000262/"
                       f"{m.group(1)}.do?menuNo={menu_no}&dong={dong_cd}")
                url_kind = "detail"
        else:
            # 상세 id가 없으면 제목 셀 텍스트만으로 기록한다.
            # 중랑구 행은 번호가 <th>라 제목 셀(td.tit)이 첫 번째 <td>이다
            # (중구와 달리 cells[1]이 아니라 cells[0]).
            cells = _td_cells(row)
            if len(cells) < 1:
                continue
            title = _clean_title(cells[0])
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        key = (title, date)
        if key in seen:
            continue
        seen.add(key)
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = url_kind
        notices.append(item)
    return notices[:10]


def parse_gangseo(html_text: str, src: dict):
    """강서구 동별 '우리동 소식'(새 gs 코드 방식) — 초안, HTML 구조 미실측.
    목록은 페이지당 10건, 각 글은 제목·등록일(YYYY-MM-DD) 노출이 확인됐다.
    상세 링크는 /<gs_code>/<숫자id>?srchCtgry=&srchStdg=<stdg>&curPage=...
    형태이다(방화1동 최신 글 gs101006/325895로 확인).
    등촌2동은 첫 페이지 상단에 번호 없는 공지 2건이 먼저 노출된다.
    여러 동에 [전체] 구청 공통 공지가 반복 노출된다.
    단, 이 파서는 실측된 사실만 반영한 초안이다. 목록 HTML 구조
    (행이 <tr>인지 <li>인지, 제목 링크·날짜 셀 위치, 고정글 구분)는
    아직 실측되지 않았다 — 브라우저가 화면으로만 읽었고 HTML 소스를
    주지 않았다. 라이브 HTML 확인 뒤 검증이 필요하고, 검증 전에는
    fragment 데이터가 우선이다. parse_jungnang 패턴(_tr_rows 행 분리,
    _is_fixed_row 제외, 상세 id가 있으면 상세 URL·없으면 목록 URL,
    (제목, 날짜) 중복 판정, 상위 10건)을 따른다."""
    notices, seen = [], set()
    gs_code = str(src["gs_code"])
    stdg = str(src["stdg"])
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        # 번호 없는 상단 공지 행(등촌2동 2건)은 _is_fixed_row의
        # '첫 셀 빈 문자열' 규칙에 걸리지 않을 수 있어 <th>도 본다.
        th = re.search(r"<th[^>]*>(.*?)</th>", row, re.S | re.I)
        if th and _strip_tags(th.group(1)) in ("공지", ""):
            continue
        m = re.search(rf"/{re.escape(gs_code)}/(\d+)\?", row)
        title = ""
        url = src["list_url"]
        url_kind = "list"
        if m:
            am = re.search(
                rf'<a[^>]*{re.escape(gs_code)}/\d+\?[^>]*>(.*?)</a>',
                row, re.S | re.I)
            title = _clean_title(am.group(1)) if am else ""
            if title:
                url = (f"https://www.gangseo.seoul.kr/{gs_code}/"
                       f"{m.group(1)}?srchCtgry=&srchStdg={stdg}")
                url_kind = "detail"
        else:
            # 상세 id가 없으면 제목 셀 텍스트만으로 기록한다.
            cells = _td_cells(row)
            if len(cells) < 1:
                continue
            title = _clean_title(cells[0])
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        key = (title, date)
        if key in seen:
            continue
        seen.add(key)
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = url_kind
        notices.append(item)
    return notices[:10]


def parse_suwon_gwonseon(html_text: str, src: dict):
    """수원 권선구 동별 bbsplus 게시판(lst.asp). 2026-12-10 라이브 실측.
    행 구조는 <th scope="row" class="num">번호</th> | <td class="file"> |
    <td class="subject"><a href="vw.asp?code=<코드>&skin_div=&no=<번호>
    &bd_gubn=1&page=1">제목</a></td> | 담당부서(동명) | 등록일(YYYY.MM.DD) |
    조회수. 15행/페이지.
    주의: _is_fixed_row을 쓰지 않는다 — 번호가 <th>에 있어 첫 <td>가
    파일 셀이라 첨부 없는 행의 첫 셀이 빈 문자열이 되어 고정글로 오인된다.
    고정글 행은 이 게시판에 없다. 긴 제목은 목록에서 '...'으로 잘리므로
    '_truncated': True로 표시해 호출자가 상세 페이지에서 전체 제목을 채운다
    (서대문구 fetch_seodaemun 패턴)."""
    notices, seen = [], set()
    code = str(src["code"])
    for row in _tr_rows(html_text):
        m = re.search(
            r'<a[^>]*href="([^"]*vw\.asp\?[^"]*code=' + re.escape(code) +
            r'[^"]*)"[^>]*>(.*?)</a>', row, re.S | re.I)
        if not m:
            continue
        href = html_lib.unescape(m.group(1))
        atitle = m.group(2)
        no = re.search(r"[?&]no=(\d+)", href)
        if not no or no.group(1) in seen:
            continue
        seen.add(no.group(1))
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = urllib.parse.urljoin(src["list_url"], href)
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        item["_truncated"] = title.endswith("...") or title.endswith("…")
        notices.append(item)
    return notices[:10]


def parse_suwon_yeongtong(html_text: str, src: dict):
    """수원 영통구 동별 bbsplus 게시판(list.asp). 2026-12-10 라이브 실측.
    행 구조는 <th class="num">번호</th> |
    <td class="subject"><a href="view.asp?code=tbl_bbs_sub<NN>0301
    &bd_gubn=1&bd_gubn_code=all&bd_chek=&skin_div=&no=<base64>&page=1
    &dong_gubun=Y&dong_div=1&dong_cn=1">제목</a></td> | 파일 |
    작성자(동명) | 작성일(YYYY.MM.DD) | 조회수. 10행/페이지.
    no는 base64 인코딩(예: MTI0NSAg = "1245 ") — href 그대로 쓴다.
    목록 제목이 '...'으로 잘릴 수 있다(매탄3동 등). '_truncated'로 표시해
    호출자가 상세 페이지에서 채우게 한다."""
    notices, seen = [], set()
    code = str(src["code"])
    for row in _tr_rows(html_text):
        m = re.search(
            r'<a[^>]*href="([^"]*view\.asp\?[^"]*code=' + re.escape(code) +
            r'[^"]*)"[^>]*>(.*?)</a>', row, re.S | re.I)
        if not m:
            continue
        href = html_lib.unescape(m.group(1))
        atitle = m.group(2)
        no = re.search(r"[?&]no=([^&]+)", href)
        if not no or no.group(1) in seen:
            continue
        seen.add(no.group(1))
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = urllib.parse.urljoin(src["list_url"], href)
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        item["_truncated"] = title.endswith("...") or title.endswith("…")
        notices.append(item)
    return notices[:10]


def parse_suwon_jangan(html_text: str, src: dict):
    """수원 장안구 '장안소식' 통합 게시판(lst.asp, 작성자 검색 필터).
    2026-12-10 라이브 실측. 행 구조는 <td class="num">번호</td> |
    <td class="subject"><a href="vw.asp?code=tbl_bbs_notice&no=<base64>
    &page=1">제목</a></td> | <td class="writer">동명</td> | 첨부 |
    <td class="date">YYYY.MM.DD</td> | 조회수. 10건/페이지.
    검색 필터(작성자=동명)가 동별 분리를 보장하므로 작성자 검사는 하지
    않는다. 고정 공지 행(토지관리과)은 _is_fixed_row으로 제외한다.
    목록 제목이 '...'으로 잘릴 수 있다. '_truncated'로 표시해 호출자가
    상세 페이지에서 채우게 한다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(
            r'<a[^>]*href="([^"]*vw\.asp\?[^"]*code=tbl_bbs_notice[^"]*'
            r'no=([^&"]+)[^"]*)"[^>]*>(.*?)</a>', row, re.S | re.I)
        if not m:
            continue
        href = html_lib.unescape(m.group(1))
        no, atitle = m.group(2), m.group(3)
        if no in seen:
            continue
        seen.add(no)
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = urllib.parse.urljoin(src["list_url"], href)
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        item["_truncated"] = title.endswith("...") or title.endswith("…")
        notices.append(item)
    return notices[:10]


def parse_suwon_paldal(html_text: str, src: dict):
    """수원 팔달구 '우리동 소식'(list.asp, tbl_bbs_sub200510 + bd_gubn).
    2026-12-10 라이브 실측. 행 구조는 <td class="num">번호</td> |
    <td class="subject"><a href="view.asp?code=tbl_bbs_sub200510
    &no=<base64>&page=1&menuid=&dong_gubn=&mnuflag=&bd_gubn=<N>">제목</a>
    </td> | 파일 | 작성부서(동명) | 작성일(YYYY.MM.DD) | 조회수. 15건/페이지.
    no는 base64 인코딩 — href 그대로 쓴다.
    목록 제목이 '...'으로 잘릴 수 있다. '_truncated'로 표시해 호출자가
    상세 페이지에서 채우게 한다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(
            r'<a[^>]*href="([^"]*view\.asp\?[^"]*code=tbl_bbs_sub200510[^"]*'
            r'no=([^&"]+)[^"]*)"[^>]*>(.*?)</a>', row, re.S | re.I)
        if not m:
            continue
        href = html_lib.unescape(m.group(1))
        no, atitle = m.group(2), m.group(3)
        if no in seen:
            continue
        seen.add(no)
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = urllib.parse.urljoin(src["list_url"], href)
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        item["_truncated"] = title.endswith("...") or title.endswith("…")
        notices.append(item)
    return notices[:10]


def parse_michuhol(html_text: str, src: dict):
    """인천 미추홀구 동네소식(board_78 + dept_sq). 2026-12-03 라이브 검증
    보고서 기준 — 2026-12-10 수집 시점 www.michuhol.go.kr이 빈 응답이라
    실측 HTML로 검증하지 못했다. 표 구조는 번호 | 제목 | 첨부 | 담당부서 |
    작성일(YYYY-MM-DD) | 조회수, 10건/페이지. 제목 링크는
    /dongoffice/board/view.do?sq=<N>&board_code=board_78&dept_sq=<NNN>
    &search=<base64 JSON> 형태이다. search는
    {"dept_sq":"<NNN>","board_code":"board_78"}의 base64로 동별 재구성한다.
    sq는 동을 가로지르는 공유 키라 sq 기준 중복 제거가 통한다."""
    notices, seen = [], set()
    dept_sq = str(src["dept_sq"])
    search_json = json.dumps({"dept_sq": dept_sq, "board_code": "board_78"},
                             separators=(",", ":"))
    search_b64 = base64.b64encode(search_json.encode("utf-8")).decode("ascii")
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(
            r'<a[^>]*href="([^"]*view\.do\?[^"]*?sq=(\d+)[^"]*)"[^>]*>(.*?)</a>',
            row, re.S | re.I)
        if not m:
            continue
        sq, atitle = m.group(2), m.group(3)
        if sq in seen:
            continue
        seen.add(sq)
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = ("https://www.michuhol.go.kr/dongoffice/board/view.do"
               f"?sq={sq}&board_code=board_78&dept_sq={dept_sq}"
               f"&search={urllib.parse.quote(search_b64, safe='')}")
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        notices.append(item)
    return notices[:10]


def parse_seohae(html_text: str, src: dict):
    """인천 서해구 동소식(bbsMsgList.do + bcd=dongnotice).
    2026-12-10 라이브 실측. 표 구조는 번호/[공지] | 제목 | 첨부 |
    담당부서 | 작성일(YYYY.MM.DD) | 조회수, 10건/페이지. 제목 링크는
    /open_content/dong/bbs/bbsMsgDetail.do?msg_seq=<N>&cate1=<동코드>
    &bcd=dongnotice&dong=<동코드>&pgno=1 형태이다.
    주의: 목록 상단 최대 5행이 [공지] 고정글이라 첫 행 날짜가 최신 글이
    아니다. [공지]행은 구청 공통 공지로 전 동에 반복 노출되므로 제외한다
    (_is_fixed_row은 "[공지]"를 잡지 못해 별도 검사).
    주의: 당일 글은 날짜 대신 'HH:MM:SS' 시각만 표시된다(가좌4동 실측).
    시각만 있으면 날짜를 수집일(KST 오늘)로 채운다."""
    notices, seen = [], set()
    code = str(src["dong_code"])
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        cells = _td_cells(row)
        if cells and "[공지]" in _strip_tags(cells[0]):
            continue
        m = re.search(
            r'<a[^>]*href="([^"]*bbsMsgDetail\.do\?[^"]*msg_seq=(\d+)[^"]*)"'
            r'[^>]*>(.*?)</a>', row, re.S | re.I)
        if not m:
            continue
        href = html_lib.unescape(m.group(1))
        seq, atitle = m.group(2), m.group(3)
        if seq in seen:
            continue
        seen.add(seq)
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, cells)
        if not date and re.search(
                r"\d{2}:\d{2}:\d{2}",
                " ".join(_strip_tags(c) for c in cells)):
            date = datetime.now(KST).date().isoformat()
        url = urllib.parse.urljoin(src["list_url"], href)
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        notices.append(item)
    return notices


def parse_yongin_giheung(html_text: str, src: dict):
    """용인 기흥구 우리동 소식(동별 dong_XX03.asp). 2026-12-10 라이브 실측.
    행 구조는 <th scope="row" class="num">번호</th> |
    <td class="subject"><a href="/_lmth/06_dong/dong_XX03.asp?mode=view
    &board_idx=<base64>&page=1">제목</a> <!-- 평문ID --></td> | 파일 |
    작성자(동명) | 등록일(YYYY-MM-DD) | 조회수. 10건/페이지.
    board_idx는 숫자 ID의 base64 — href 그대로 쓴다.
    목록 제목이 '...'으로 잘릴 수 있다(47건 실측). '_truncated'로 표시해
    호출자가 상세 페이지에서 채우게 한다."""
    notices, seen = [], set()
    xx = str(src["dong_code"])
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(
            r'<a[^>]*href="([^"]*dong_' + re.escape(xx) + r'03\.asp\?[^"]*'
            r'board_idx=([^&"]+)[^"]*)"[^>]*>(.*?)</a>', row, re.S | re.I)
        if not m:
            continue
        href = html_lib.unescape(m.group(1))
        idx, atitle = m.group(2), m.group(3)
        if idx in seen:
            continue
        seen.add(idx)
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = urllib.parse.urljoin(src["list_url"], href)
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        item["_truncated"] = title.endswith("...") or title.endswith("…")
        notices.append(item)
    return notices[:10]


def parse_yongin_suji(html_text: str, src: dict):
    """용인 수지구 동소식(동별 06centerXX03.asp, EUC-KR).
    2026-12-10 라이브 실측(EUC-KR 디코드 후). 행 구조는
    <th class="num">번호</th> |
    <td class="subject"><a href="/lmth/06centerXX03.asp?no=<base64>
    &page=1&block=1">제목<span class="new">새글</span></a></td> | 파일 |
    작성자(동) | 작성일(YYYY.MM.DD) | 조회수. 15건/페이지.
    no=는 숫자 뒤 공백 1개를 포함한 base64(예: '42568 ' → NDI1Njgg) —
    href 그대로 쓴다. 제목 끝 '새글' 배지는 _clean_title이 제거한다.
    주의: 풍덕천1동 페이지는 15건 중 8건만 자가 글이고 7건이 타동 글이라
    작성자 열이 해당 동인 행만 취한다. 2025-03-20 고정 공지
    ('기관추천 장애인 특별공급 안내 (모바일 알림신청 가능)')는 제외한다."""
    notices, seen = [], set()
    xx = str(src["dong_code"])
    want = src["dong"]
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(
            r'<a[^>]*href="([^"]*06center' + re.escape(xx) + r'03\.asp\?[^"]*'
            r'no=([^&"]+)[^"]*)"[^>]*>(.*?)</a>', row, re.S | re.I)
        if not m:
            continue
        href = html_lib.unescape(m.group(1))
        no, atitle = m.group(2), m.group(3)
        if no in seen:
            continue
        seen.add(no)
        cells = _td_cells(row)
        writer = _strip_tags(cells[2]) if len(cells) > 2 else ""
        if writer != want:
            continue
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, cells)
        if title == SUJI_FIXED_TITLE:
            continue
        url = urllib.parse.urljoin(src["list_url"], href)
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        notices.append(item)
    return notices[:10]


# ---------------------------------------------------------------- v0.15
def parse_goyang(html_text: str, src: dict):
    """고양시 통합 보드 1페이지. 제목 링크는 fnView('1071','<seq>')이다.
    담당부서 셀(인덱스 2)이 해당 동과 일치하는 행만 수집한다. 제목 셀의
    카테고리 span([동명])과 HTML 주석을 제거한다. 날짜가 비어 있으면
    q_bbscttSn 앞 8자리(YYYYMMDD)에서 파생한다(노원구 패턴과 동일)."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(r"fnView\('1071','(\d+)'", row)
        if not m:
            continue
        seq = m.group(1)
        if seq in seen:
            continue
        seen.add(seq)
        cells = _td_cells(row)
        if len(cells) < 4:
            continue
        dept = _strip_tags(cells[2])
        if dept != src["dong"]:
            continue
        cell = re.sub(r"<!--.*?-->", " ", cells[1], flags=re.S)
        cell = re.sub(r'<span class="category">.*?</span>', " ", cell,
                      flags=re.S | re.I)
        title = _clean_title(cell)
        if not title:
            continue
        date = _extract_date(row, cells)
        if not date:
            if len(seq) >= 8 and seq[:8].isdigit():
                date = f"{seq[0:4]}-{seq[4:6]}-{seq[6:8]}"
            else:
                continue
        url = (f"https://www.goyang.go.kr/dong/user/bbs/BD_selectBbs.do"
               f"?q_bbsCode=1071&q_bbscttSn={seq}")
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        notices.append(item)
    return notices


def parse_hwaseong(html_text: str, src: dict):
    """화성시 통합 보드 1페이지. 제목 링크는 BD_selectBbs.do?q_bbscttSn=<sn>.
    담당부서 셀(인덱스 2)이 해당 동과 일치하는 행만 수집한다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(
            r'<a[^>]*href="([^"]*BD_selectBbs\.do\?[^"]*q_bbscttSn=(\d+)[^"]*)"'
            r'[^>]*>(.*?)</a>', row, re.S | re.I)
        if not m:
            continue
        href, sn, atitle = m.group(1), m.group(2), m.group(3)
        if sn in seen:
            continue
        seen.add(sn)
        cells = _td_cells(row)
        if len(cells) < 4:
            continue
        dept = _strip_tags(cells[2])
        if dept != src["dong"]:
            continue
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, cells)
        if not date:
            continue
        url = "https://www.hscity.go.kr" + href.strip().replace("&amp;", "&")
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        notices.append(item)
    return notices


def parse_ansan(html_text: str, src: dict):
    """안산시 동별 보드 1페이지. 제목 링크는 fnGoDetail(<bbs_seq>)이다.
    고정 공지([공지] 행)는 _is_fixed_row으로 제외한다. 상세 URL은 페이지 내
    JS 패턴에서 확인한 GET selectBbsDetail.do?bbs_code=..&bbs_seq=.. 로 만든다
    (2026-12-10 라이브 검증: 200, 제목 본문 확인)."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(r"fnGoDetail\(\s*(\d+)\s*\)", row)
        if not m:
            continue
        seq = m.group(1)
        if seq in seen:
            continue
        seen.add(seq)
        am = re.search(r"<a[^>]*>(.*?)</a>", row, re.S | re.I)
        title = _clean_title(am.group(1)) if am else ""
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        if not date:
            continue
        url = (f"https://www.ansan.go.kr/{src['gu_path']}/common/bbs/"
               f"selectBbsDetail.do?bbs_code={src['bbs_code']}&bbs_seq={seq}")
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        notices.append(item)
    return notices


def parse_pyeongtaek(html_text: str, src: dict):
    """평택시 동별 보드 1페이지. 제목 링크는 boardViewRenewal('listForm',
    ..., '<Y|N>', '41', '<idx>', ...)이다. 비공개글('N')은 열람 불가라 제외.
    상세 URL은 페이지 내 JS 패턴에서 확인한
    /org/board/post/view.do?bcIdx=41&mid=..&idx=.. 로 만든다
    (2026-12-10 라이브 검증: 200, 제목 본문 확인)."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(
            r"boardViewRenewal\('listForm', '[^']*', '(Y|N)', '41', "
            r"'(\d+)', '(\d+)', '1'\)", row)
        if not m:
            continue
        if m.group(1) != "Y":
            continue
        idx = m.group(2)
        if idx in seen:
            continue
        seen.add(idx)
        am = re.search(r"<a[^>]*>(.*?)</a>", row, re.S | re.I)
        title = _clean_title(am.group(1)) if am else ""
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        if not date:
            continue
        url = (f"https://www.pyeongtaek.go.kr/org/board/post/view.do"
               f"?bcIdx=41&mid={src['mid']}&idx={idx}")
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        notices.append(item)
    return notices


def parse_bucheon(html_text: str, src: dict):
    """부천시 basicboard div 목록. <ul class="tbody list"><li> 단위이며
    제목 링크는 ./view?menuid=..&boardtypeid=..&boardid=<글번호>이다.
    날짜는 <div class="cell date">에서 읽는다."""
    notices, seen = [], set()
    m = re.search(r'<ul class="tbody list">(.*?)</ul>', html_text, re.S | re.I)
    if not m:
        return notices
    for li in re.findall(r"<li>(.*?)</li>", m.group(1), re.S | re.I):
        am = re.search(
            r'<a[^>]*href="([^"]*basicboard/view\?[^"]*boardid=(\d+)[^"]*)"[^>]*>(.*?)</a>',
            li, re.S | re.I)
        if not am:
            am = re.search(
                r'<a[^>]*href="(\./view\?[^"]*boardid=(\d+)[^"]*)"[^>]*>(.*?)</a>',
                li, re.S | re.I)
        if not am:
            continue
        href = html_lib.unescape(am.group(1))
        postid, atitle = am.group(2), am.group(3)
        if postid in seen:
            continue
        seen.add(postid)
        title = _clean_title(atitle)
        if not title:
            continue
        dm = re.search(r'<div class="cell date">(.*?)</div>', li, re.S | re.I)
        date = _extract_date(dm.group(1)) if dm else ""
        if not date:
            date = _extract_date(li)
        url = urllib.parse.urljoin(src["list_url"], href)
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        notices.append(item)
    return notices


def _parse_incheon3_table(html_text: str, src: dict, link_re: str,
                          dept_idx=None, title_check=None):
    """연수·제물포·영종 공통 표 파서. link_re는 (href, key, title_html) 그룹을
    뽑는다. dept_idx가 주어지면 해당 셀(담당부서)이 동명과 일치하는지 교차
    검증하고, title_check가 주어지면 페이지 <title>에 동명이 있는지 확인한다.
    당일 글은 날짜 대신 시각(HH:MM:SS)만 표시되므로 수집일(오늘)로 채운다
    (서해구 패턴과 동일)."""
    notices, seen = [], set()
    dept_ok = dept_idx is None
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(link_re, row, re.S | re.I)
        if not m:
            continue
        href = html_lib.unescape(m.group(1))
        key, atitle = m.group(2), m.group(3)
        if key in seen:
            continue
        seen.add(key)
        title = _clean_title(atitle)
        title = re.sub(r"\s*(NEW\s*)?(새로운 글|새 글)\s*$", "", title)
        title = re.sub(r"\s*NEW\s*$", "", title, flags=re.I).strip()
        if not title:
            continue
        cells = _td_cells(row)
        if dept_idx is not None and cells and len(cells) > dept_idx:
            if _strip_tags(cells[dept_idx]) == src["dong"]:
                dept_ok = True
        date = _extract_date(row, cells)
        if not date and re.search(r"\d{2}:\d{2}:\d{2}",
                                  " ".join(_strip_tags(c) for c in cells)):
            date = datetime.now(KST).date().isoformat()
        if not date:
            continue
        url = urllib.parse.urljoin(src["list_url"], href)
        item = _notice(src["region"], src["board"], title, date, url)
        item["url_kind"] = "detail"
        notices.append(item)
        if len(notices) >= 10:
            break
    if title_check:
        mt = re.search(r"<title>(.*?)</title>", html_text, re.S | re.I)
        title_ok = bool(mt) and title_check in _strip_tags(mt.group(1))
    else:
        title_ok = True
    return notices, dept_ok and title_ok


def parse_yeonsu(html_text: str, src: dict):
    """연수구 .asp 보드. 상세 링크는 dongnews.asp?page=v&seq=<N>이다."""
    link_re = (r'<a[^>]*href="([^"]*dongnews\.asp\?page=v[^"]*?seq=(\d+)'
               r'[^"]*)"[^>]*>(.*?)</a>')
    notices, ok = _parse_incheon3_table(html_text, src, link_re, dept_idx=3)
    return notices if ok else []


def parse_jemulpo(html_text: str, src: dict):
    """제물포구 JSP 보드. 상세 링크는 bbsMsgDetail.do?msg_seq=<N>이다.
    페이지 <title>에 동명이 있는지와 상세 링크의 dong 파라미터가 해당 동
    코드인지도 확인한다."""
    link_re = (r'<a[^>]*href="([^"]*bbsMsgDetail\.do\?[^"]*?msg_seq=(\d+)'
               r'[^"]*)"[^>]*>(.*?)</a>')
    notices, ok = _parse_incheon3_table(html_text, src, link_re,
                                        title_check=src["dong"])
    if notices and not all(f"dong={src['dong_code']}" in n["url"]
                           for n in notices):
        return []
    return notices if ok else []


def parse_yeongjong(html_text: str, src: dict):
    """영종구 pst 보드. 상세 링크는 view.do?pst_id=dong_tidings&pst_sn=<N>이다."""
    link_re = (r'<a[^>]*href="([^"]*view\.do\?pst_id=dong_tidings'
               r'[^"]*?pst_sn=(\d+)[^"]*)"[^>]*>(.*?)</a>')
    notices, ok = _parse_incheon3_table(html_text, src, link_re, dept_idx=3)
    return notices if ok else []


def parse_gwanak(html_text: str, src: dict):
    """관악구 우리동소식(cbIdx=366). 제목 링크는 onclick doBbsFView(...)이다.
    목록 1페이지에 최신 10개가 있다. 작성일은 행의 날짜 셀(YYYY.MM.DD)에서 읽는다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(
            r"doBbsFView\('(\d+)','(\d+)','16010100','(\d+)'\)", row)
        if not m:
            continue
        cb_idx, bc_idx, parent_seq = m.group(1), m.group(2), m.group(3)
        if bc_idx in seen:
            continue
        seen.add(bc_idx)
        am = re.search(r"<a[^>]*doBbsFView[^>]*>(.*?)</a>", row, re.S)
        title = _clean_title(am.group(1)) if am else ""
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = ("https://www.gwanak.go.kr/site/gwanak/ex/bbs/View.do"
               f"?cbIdx=366&bcIdx={bc_idx}&deptCode={src['dept_code']}"
               f"&parentSeq={parent_seq}")
        notices.append(_notice(src["region"], src["board"], title, date, url))
    return notices[:10]


def parse_gangdong(html_text: str, src: dict):
    """강동구 동별 새소식 게시판. 제목 <a class="art">의 href에 게시글 id가 있다.
    목록 1페이지에 최신 10개가 있다(상일2동은 15개 반환 — 상위 10개만 쓴다).
    번호 셀이 숫자가 아닌 행(상단 고정 공지)은 건너뛴다. 작성일은 행의 날짜 셀에서 읽는다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        cells = _td_cells(row)
        # 번호 셀이 숫자가 아니면 상단 고정 공지 행이라 건너뛴다.
        if not cells or not _strip_tags(cells[0]).isdigit():
            continue
        m = re.search(
            r'<a[^>]*class="art"[^>]*href="(/web/dongrenew/bbs[^"]*/news_[^"]*/(\d+)\?[^"]*)"[^>]*>(.*?)</a>',
            row, re.S | re.I)
        if not m:
            continue
        href, num, atitle = m.group(1), m.group(2), m.group(3)
        if num in seen:
            continue
        seen.add(num)
        title = _clean_title(atitle)
        if not title:
            continue
        date = _extract_date(row, cells)
        url = urllib.parse.urljoin(src["list_url"], html_lib.unescape(href))
        notices.append(_notice(src["region"], src["board"], title, date, url))
    return notices[:10]


def parse_gwangjin_list(html_text: str, src: dict):
    """광진구 우리마을소식 1페이지. {nttId: (title, date, url)}를 돌려준다.
    목록은 <div class="bdList"> 구조라 기존 <tr> 파서는 안 맞는다.
    날짜 <span class="date">는 첨부파일 블록 뒤에 있어, 다음 항목 앵커까지를
    구간으로 잡아 그 안에서 찾는다."""
    items = {}
    anchors = list(re.finditer(
        r'href="(/dong/bbs/B0000127/view\.do\?nttId=(\d+)&menuNo=\d+&dongCd=\d+&pageIndex=\d+)"[^>]*>\s*<span class="tit">(.*?)</span>',
        html_text, re.S))
    for i, a in enumerate(anchors):
        ntt, title = a.group(2), _clean_title(a.group(3))
        if not title or ntt in items:
            continue
        seg = html_text[a.end():anchors[i + 1].start() if i + 1 < len(anchors) else len(html_text)]
        d = re.search(r'<span class="date">\s*(\d{4}-\d{2}-\d{2})\s*</span>', seg)
        date = d.group(1) if d else ""
        url = urllib.parse.urljoin(src["list_url"], html_lib.unescape(a.group(1)))
        items[ntt] = (title, date, url)
    return items


def fetch_gwangjin(max_pages: int = 3):
    """광진구 15개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    1페이지는 고정글만 나오고 최신 일반글이 2페이지에 섞여 있어 1~3페이지를
    합쳐 날짜 내림차순 상위 10개를 뽑는다. 고정글도 최신 실제 글이라 포함한다.
    날짜가 안 보이는 항목은 상세 페이지를 직접 확인한다(드물다)."""
    base = "https://www.gwangjin.go.kr"
    per_dong, status = {}, "ok"
    for dong, cd, menu in GWANGJIN_DONGS:
        list_url = f"{base}/dong/bbs/B0000127/list.do?menuNo={menu}&dongCd={cd}"
        src = {"region": f"서울 광진구 {dong}", "board": "우리마을소식", "list_url": list_url}
        merged = {}
        for page in range(1, max_pages + 1):
            html_text, st = fetch_html(f"{list_url}&pageIndex={page}", timeout=25)
            if html_text is None:
                status = st
                continue
            for ntt, (title, date, url) in parse_gwangjin_list(html_text, src).items():
                if ntt not in merged:
                    merged[ntt] = (title, date, url)
            time.sleep(0.3)
            if len(merged) >= 10 and page >= 2:
                break
        notices = []
        for title, date, url in sorted(merged.values(), key=lambda x: x[1], reverse=True)[:10]:
            if not date:
                # 날짜가 목록에 없으면 상세 페이지에서 확인한다.
                try:
                    vt, _ = fetch_html(url, timeout=25)
                    d = re.search(r'<span class="date">\s*(\d{4}-\d{2}-\d{2})\s*</span>', vt or "")
                    date = d.group(1) if d else ""
                except Exception:
                    pass
            notices.append({"title": title, "category": classify(title), "date": date,
                            "region": f"서울 광진구 {dong}", "source": "우리마을소식",
                            "url": url, "gu": "서울 광진구", "dong": dong, "url_kind": "detail"})
        per_dong[dong] = notices
        print(f"  서울 광진구 {dong}: ok notices={len(notices)}")
    return per_dong, status


def parse_dongjak_list(html_text: str, src: dict):
    """동작구 동네소식 1페이지. 고정글(공지) 행도 최신 실제 글이라 포함한다.
    nttId로 중복을 제거한다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        m = re.search(
            r'href="(/dong/bbs/B0000301/view\.do\?nttId=(\d+)&menuNo=\d+&dongCd=\d+&pageIndex=\d+)"',
            row)
        if not m or m.group(2) in seen:
            continue
        seen.add(m.group(2))
        cells = _td_cells(row)
        txt = [_strip_tags(c) for c in cells]
        if len(txt) < 4:
            continue
        title = txt[1]
        if not title:
            continue
        date = txt[3] if re.match(r"\d{4}-\d{2}-\d{2}", txt[3]) else ""
        url = urllib.parse.urljoin(src["list_url"], html_lib.unescape(m.group(1)))
        notices.append({"title": title, "category": classify(title), "date": date,
                        "region": src["region"], "source": src["board"], "url": url,
                        "gu": src["gu"], "dong": src["dong"], "url_kind": "detail"})
    return notices


def fetch_dongjak(max_pages: int = 3):
    """동작구 15개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    1페이지에 10개가 안 차는 동이 있어 페이지 순회하며 nttId 중복을 제거하고
    날짜 내림차순 상위 10개를 뽑는다."""
    base = "https://www.dongjak.go.kr"
    per_dong, status = {}, "ok"
    for dong, cd, menu in DONGJAK_DONGS:
        list_url = f"{base}/dong/bbs/B0000301/list.do?menuNo={menu}&dongCd={cd}"
        src = {"gu": "서울 동작구", "dong": dong, "region": f"서울 동작구 {dong}",
               "board": "동네소식", "list_url": list_url}
        merged, seen = {}, set()
        for page in range(1, max_pages + 1):
            html_text, st = fetch_html(f"{list_url}&pageIndex={page}", timeout=25)
            if html_text is None:
                status = st
                continue
            for n in parse_dongjak_list(html_text, src):
                key = re.search(r"nttId=(\d+)", n["url"])
                key = key.group(1) if key else n["url"]
                if key not in seen:
                    seen.add(key)
                    merged[key] = n
            time.sleep(0.3)
            if len(merged) >= 10:
                break
        lst = sorted(merged.values(), key=lambda n: n.get("date", ""), reverse=True)[:10]
        per_dong[dong] = lst
        print(f"  서울 동작구 {dong}: ok notices={len(lst)}")
    return per_dong, status


def _fetch_euckr(url: str, timeout: int = 25):
    """서대문구 동 페이지는 EUC-KR이다. 바이트를 받아 euc-kr로 직접 디코드한다.
    meta에는 utf-8이 적혀 있어도 실제 바이트는 EUC-KR이라 fetch_html()을 그대로
    쓰면 한글이 깨진다. 실패하면 (None, 상태문자열)을 돌려준다."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
    except Exception as e:
        return None, f"fetch_failed:{type(e).__name__}"
    return raw.decode("euc-kr", errors="replace"), "ok"


def parse_seodaemun_list(html_text: str, slug: str, dong: str):
    """서대문구 우리동소식 1페이지. 제목이 '...'으로 잘린 항목은
    ('_truncated': True)로 표시해 호출자가 상세 페이지에서 채우게 한다."""
    base = "https://www.sdm.go.kr"
    list_url = f"{base}/dong/{slug}/citizen/notice.do"
    items = []
    for row in _tr_rows(html_text):
        vm = re.search(r"goView\('(\d+)'\)", row)
        if not vm:
            continue
        seq = vm.group(1)
        cells = _td_cells(row)
        txt = [_strip_tags(c) for c in cells]
        if len(txt) < 4:
            continue
        title = txt[1]
        date = ""
        dm = re.search(r"(\d{4})\.(\d{1,2})\.(\d{1,2})", txt[3])
        if dm:
            date = f"{dm.group(1)}-{int(dm.group(2)):02d}-{int(dm.group(3)):02d}"
        view_url = f"{list_url}?mode=view&sdmBoardSeq={seq}"
        items.append({"title": title, "category": classify(title), "date": date,
                      "region": f"서울 서대문구 {dong}", "source": "우리동소식",
                      "url": view_url, "gu": "서울 서대문구", "dong": dong,
                      "url_kind": "detail", "_seq": seq,
                      "_truncated": title.endswith("...") or title.endswith("…")})
    return items


def fetch_seodaemun():
    """서대문구 14개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    목록 제목이 잘린 글은 상세 페이지를 직접 가져와 전체 제목으로 바꾼다."""
    per_dong, status = {}, "ok"
    for dong, slug in SEODAEMUN_DONGS:
        list_url = f"https://www.sdm.go.kr/dong/{slug}/citizen/notice.do"
        html_text, st = _fetch_euckr(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  서울 서대문구 {dong}: {st} notices=0")
            continue
        items = parse_seodaemun_list(html_text, slug, dong)
        for n in items:
            if n.pop("_truncated", False):
                vt, vst = _fetch_euckr(n["url"], timeout=25)
                if vt is not None:
                    fm = re.search(r"<th[^>]*>제목</th>\s*<td[^>]*>(.*?)</td>", vt, re.S)
                    if fm:
                        n["title"] = _strip_tags(fm.group(1))
                        n["category"] = classify(n["title"])
                time.sleep(0.3)
            n.pop("_seq", None)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  서울 서대문구 {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def parse_yangcheon(html_text: str, src: dict):
    """양천구 동별 '우리동소식' 목록 1페이지.
    고정글(<tr class="notice">)은 건너뛴다. 제목은 wdigm_title('...') 안에 있고,
    상세 식별자는 onclick doBbsFView('cbIdx','bcIdx',...)에서 읽는다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if re.search(r'class="notice"', row) or "post-notice" in row:
            continue
        m = re.search(r"doBbsFView\('(\d+)','(\d+)'", row)
        if not m:
            continue
        cb_idx, bc_idx = m.group(1), m.group(2)
        if bc_idx in seen:
            continue
        seen.add(bc_idx)
        tm = re.search(r"wdigm_title\('((?:[^'\\]|\\.)*)'\)", row)
        if not tm:
            continue
        title = _clean_title(tm.group(1).replace("\\'", "'")
                                     .replace('\\"', '"')
                                     .replace("\\\\", "\\"))
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = (f"https://www.yangcheon.go.kr/site/{src['slug']}/ex/bbs/View.do"
               f"?cbIdx={cb_idx}&bcIdx={bc_idx}&parentSeq={bc_idx}")
        notices.append(_notice(src["region"], src["board"], title, date, url))
    return notices


def fetch_yangcheon(max_pages: int = 2):
    """양천구 18개 동을 돈다. {dong: [notices]}와 상태를 돌려준다.
    cbIdx는 레지스트리(registry-yangcheon.yaml)에 이미 기록된 값을 쓴다.
    목록 1페이지에 고정글이 섞여 일반글이 10건이 안 되므로 2페이지까지 본다."""
    per_dong = {}
    status = "ok"
    for dong, slug, cb_idx in YANGCHEON_DONGS:
        list_url = (f"https://www.yangcheon.go.kr/site/{slug}/ex/bbs/List.do"
                    f"?cbIdx={cb_idx}")
        src = {"gu": "서울 양천구", "dong": dong, "slug": slug,
               "region": f"서울 양천구 {dong}", "board": "우리동소식",
               "list_url": list_url}
        collected, seen_urls = [], set()
        for page in range(1, max_pages + 1):
            html_text, st = fetch_html(f"{list_url}&pageIndex={page}", timeout=25)
            if html_text is None:
                status = st
                break
            for n in parse_yangcheon(html_text, src):
                if n["url"] in seen_urls:
                    continue
                seen_urls.add(n["url"])
                collected.append(n)
            if len(collected) >= 10:
                break
            time.sleep(0.5)
        collected.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = collected[:10]
        print(f"  서울 양천구 {dong}: {status} notices={len(per_dong[dong])}")
    return per_dong, status

def parse_seocho(html_text: str, gu: str, dong: str, code: str):
    """서초구 동별 공지사항(DongList) 1페이지."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(r"DongView\.do\?cbIdx=57&(?:amp;)?bcidx=(\d+)", row, re.I)
        if not m or m.group(1) in seen:
            continue
        seen.add(m.group(1))
        am = re.search(r"<a[^>]*DongView[^>]*>(.*?)</a>", row, re.S | re.I)
        title = _clean_title(am.group(1)) if am else ""
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = (f"https://www.seocho.go.kr/site/seocho/ex/bbs/DongView.do"
               f"?cbIdx=57&bcIdx={m.group(1)}&dongCode={code}")
        notices.append({"title": title, "category": classify(title), "date": date,
                        "region": f"{gu} {dong}", "source": "공지사항",
                        "url": url, "gu": gu, "dong": dong, "url_kind": "detail"})
    notices.sort(key=lambda n: n.get("date", ""), reverse=True)
    return notices[:10]


def fetch_seocho():
    """서초구 18개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    목록 1페이지에 최신 10개가 있다. 실패한 동은 빈 리스트를 돌려주고
    호출자(main)가 기존 소식을 유지한다."""
    per_dong, status = {}, "ok"
    for dong, code in SEOCHO_DONGS:
        list_url = ("https://www.seocho.go.kr/site/seocho/ex/bbs/DongList.do"
                    f"?cbIdx=57&dongCode={code}")
        html_text, st = fetch_html(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  서울 서초구 {dong}: {st} notices=0")
            continue
        per_dong[dong] = parse_seocho(html_text, "서울 서초구", dong, code)
        print(f"  서울 서초구 {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.4)
    return per_dong, status


def parse_mapo_dong(html_text: str, gu: str, dong: str, slug: str):
    """마포구 우리동네소식 1페이지. 제목 <a>의 townnews/{id}를 상세 식별자로 쓴다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(rf"/site/{re.escape(slug)}/board/townnews/(\d+)", row)
        if not m or m.group(1) in seen:
            continue
        seen.add(m.group(1))
        am = re.search(r"<a[^>]*townnews/\d+[^>]*>(.*?)</a>", row, re.S)
        title = _clean_title(am.group(1)) if am else ""
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = f"https://www.mapo.go.kr/site/{slug}/board/townnews/{m.group(1)}"
        notices.append({"title": title, "category": classify(title), "date": date,
                        "region": f"{gu} {dong}", "source": "우리동네소식",
                        "url": url, "gu": gu, "dong": dong, "url_kind": "detail"})
    notices.sort(key=lambda n: n.get("date", ""), reverse=True)
    return notices[:10]


def fetch_mapo_dong():
    """마포구 16개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    목록 1페이지에 최신 10개가 있다. 실패한 동은 빈 리스트를 돌려주고
    호출자(main)가 기존 소식을 유지한다."""
    per_dong, status = {}, "ok"
    for dong, slug in MAPO_DONGS:
        list_url = f"https://www.mapo.go.kr/site/{slug}/board/townnews/list"
        html_text, st = fetch_html(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  서울 마포구 {dong}: {st} notices=0")
            continue
        per_dong[dong] = parse_mapo_dong(html_text, "서울 마포구", dong, slug)
        print(f"  서울 마포구 {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.4)
    return per_dong, status



def parse_dobong(html_text: str, gu: str, dong: str, code: str):
    """도봉구 동별 '동 소식 공지사항'(bbs.asp) 1페이지.
    제목 <a>의 bbs.asp?bmode=D&pcode=<id>&code=<code>를 상세 식별자로 쓴다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(r"bbs\.asp\?bmode=D(?:&amp;|&)pcode=(\d+)(?:&amp;|&)code=(\d+)", row)
        if not m or m.group(1) in seen:
            continue
        seen.add(m.group(1))
        am = re.search(r"<a[^>]*bmode=D[^>]*>(.*?)</a>", row, re.S)
        title = _clean_title(am.group(1)) if am else ""
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = (f"https://www.dobong.go.kr/dong/bbs.asp"
               f"?bmode=D&pcode={m.group(1)}&code={code}")
        notices.append({"title": title, "category": classify(title), "date": date,
                        "region": f"{gu} {dong}", "source": "동 소식 공지사항",
                        "url": url, "gu": gu, "dong": dong, "url_kind": "detail"})
    notices.sort(key=lambda n: n.get("date", ""), reverse=True)
    return notices[:10]


def fetch_dobong():
    """도봉구 14개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    목록 1페이지에 최신 10개가 있다. 실패한 동은 빈 리스트를 돌려주고
    호출자(main)가 기존 소식을 유지한다."""
    per_dong, status = {}, "ok"
    for dong, code in DOBONG_DONGS:
        list_url = f"https://www.dobong.go.kr/dong/bbs.asp?code={code}"
        html_text, st = fetch_html(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  서울 도봉구 {dong}: {st} notices=0")
            continue
        per_dong[dong] = parse_dobong(html_text, "서울 도봉구", dong, code)
        print(f"  서울 도봉구 {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.4)
    return per_dong, status


def parse_gangbuk(html_text: str, gu: str, dong: str, menu_no: str, dong_cd: str):
    """강북구 동별 게시판 B0000199 '우리동소식' 1페이지.
    제목 <a>의 view.do?nttId=<id>를 상세 식별자로 쓴다."""
    notices, seen = [], set()
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(r"/dong/bbs/B0000199/view\.do\?menuNo=(\d+)&(?:amp;)?nttId=(\d+)&(?:amp;)?dongCd=(\d+)", row)
        if not m or m.group(2) in seen:
            continue
        seen.add(m.group(2))
        am = re.search(r"<a[^>]*view\.do[^>]*>(.*?)</a>", row, re.S)
        title = _clean_title(am.group(1)) if am else ""
        if not title:
            continue
        date = _extract_date(row, _td_cells(row))
        url = (f"https://gangbuk.go.kr:18000/dong/bbs/B0000199/view.do"
               f"?menuNo={menu_no}&nttId={m.group(2)}&dongCd={dong_cd}")
        notices.append({"title": title, "category": classify(title), "date": date,
                        "region": f"{gu} {dong}", "source": "우리동소식",
                        "url": url, "gu": gu, "dong": dong, "url_kind": "detail"})
    notices.sort(key=lambda n: n.get("date", ""), reverse=True)
    return notices[:10]


def fetch_gangbuk():
    """강북구 13개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    curl로는 gangbuk.go.kr:18000 직접 가져오기 HTTP 200이나, 이 서버 urllib로는
    프록시에서 :18000이 막혀 실패할 수 있다. 실패한 동은 빈 리스트를 돌려주고
    호출자(main)가 기존 소식을 유지한다."""
    per_dong, status = {}, "ok"
    for dong, dong_cd, menu_no in GANGBUK_DONGS:
        list_url = (f"https://gangbuk.go.kr:18000/dong/bbs/B0000199/list.do"
                    f"?menuNo={menu_no}&dongCd={dong_cd}")
        html_text, st = fetch_html(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  서울 강북구 {dong}: {st} notices=0")
            continue
        per_dong[dong] = parse_gangbuk(html_text, "서울 강북구", dong, menu_no, dong_cd)
        print(f"  서울 강북구 {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.4)
    return per_dong, status


def fetch_suwon_gwonseon():
    """수원 권선구 12개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    목록 제목이 '...'으로 잘린 글은 상세 페이지를 직접 가져와 <title>에서
    전체 제목으로 바꾼다(서대문구 fetch_seodaemun 패턴)."""
    per_dong, status = {}, "ok"
    for dong, code, dong_param in SUWON_GWONSEON_DONGS:
        list_url = ("https://ksun.suwon.go.kr/bbsplus/lst.asp?mnuflag="
                    f"&code={code}&skin_div=no")
        if dong_param:
            list_url += f"&dong={urllib.parse.quote(dong_param)}"
        src = {"region": f"경기 수원시 권선구 {dong}", "board": "우리동 소식",
               "kind": "suwon_gwonseon", "code": code, "list_url": list_url}
        html_text, st = fetch_html(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  경기 수원시 권선구 {dong}: {st} notices=0")
            continue
        items = parse_suwon_gwonseon(html_text, src)
        for n in items:
            if n.pop("_truncated", False):
                vt, vst = fetch_html(n["url"], timeout=25)
                if vt is not None:
                    # 상세 페이지 <title>은
                    # "행정복지센터 > 동소식 > 세류1동 동소식 > <전체 제목> 게시물 상세보기"
                    # 형태이다. 마지막 " > " 뒤가 전체 제목이다.
                    tm = re.search(r"<title>(.*?)</title>", vt, re.S | re.I)
                    if tm:
                        full = html_lib.unescape(tm.group(1)).strip()
                        if " > " in full:
                            full = full.rsplit(" > ", 1)[-1]
                        full = re.sub(r"\s*게시물 상세보기\s*$", "",
                                      full).strip()
                        if full:
                            n["title"] = full
                            n["category"] = classify(n["title"])
                time.sleep(0.3)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  경기 수원시 권선구 {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_suwon_yeongtong():
    """수원 영통구 12개 동을 돌아 {dong: [notices]}와 상태를 돌려준다."""
    per_dong, status = {}, "ok"
    for dong, code, dong_nm in SUWON_YEONGTONG_DONGS:
        list_url = ("https://yt.suwon.go.kr/_bbsplus/list.asp"
                    f"?code={code}&dong_gubun=Y&dong_div=1&dong_nm={dong_nm}&dong_cn=1")
        src = {"region": f"경기 수원시 영통구 {dong}", "board": "동소식",
               "kind": "suwon_yeongtong", "code": code, "list_url": list_url}
        html_text, st = fetch_html(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  경기 수원시 영통구 {dong}: {st} notices=0")
            continue
        items = parse_suwon_yeongtong(html_text, src)
        for n in items:
            if n.pop("_truncated", False):
                vt, vst = fetch_html(n["url"], timeout=25)
                if vt is not None:
                    # 상세 페이지 <title>은
                    # "영통구청 > 구정정보 > 새소식 > 행정복지센터소식 > <전체 제목>"
                    # 형태이다. 마지막 " > " 뒤가 전체 제목이다.
                    # 주의: <title>은 동명과 제목을 붙여 놓는다
                    # (예: '매탄3동「고양창릉...」...'). 동명은 떼고 저장한다.
                    tm = re.search(r"<title>(.*?)</title>", vt, re.S | re.I)
                    if tm:
                        full = html_lib.unescape(tm.group(1)).strip()
                        if " > " in full:
                            full = full.rsplit(" > ", 1)[-1]
                        full = re.sub(r"\s*게시물 상세보기\s*$", "",
                                      full).strip()
                        if full.startswith(dong):
                            full = full[len(dong):].strip()
                        if full:
                            n["title"] = full
                            n["category"] = classify(n["title"])
                time.sleep(0.3)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  경기 수원시 영통구 {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_suwon_jangan():
    """수원 장안구 10개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    통합 게시판(tbl_bbs_notice)을 작성자(동명) 검색으로 동별 분리한다.
    목록 제목이 '...'으로 잘린 글은 상세 페이지를 직접 가져와
    <div class="view"> 안 <div class="title"><h4>전체 제목</h4>으로
    바꾼다(기흥구 fetch_yongin_giheung 패턴)."""
    per_dong, status = {}, "ok"
    for dong in SUWON_JANGAN_DONGS:
        list_url = ("https://jangan.suwon.go.kr/bbsplus/lst.asp"
                    "?code=tbl_bbs_notice&strSearch_div=writer"
                    f"&strSearch_text={urllib.parse.quote(dong)}&bd_gubn=")
        src = {"region": f"경기 수원시 장안구 {dong}", "board": "장안소식",
               "kind": "suwon_jangan", "list_url": list_url}
        html_text, st = None, ""
        for _try in range(2):
            html_text, st = fetch_html(list_url, timeout=25)
            if html_text is not None:
                break
            if _try < 1:
                time.sleep(1.0)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  경기 수원시 장안구 {dong}: {st} notices=0")
            continue
        items = parse_suwon_jangan(html_text, src)
        for n in items:
            if n.pop("_truncated", False):
                vt, vst = fetch_html(n["url"], timeout=25)
                if vt is not None:
                    tm = re.search(
                        r'<div class="view">.*?<div class="title">\s*<h4>(.*?)</h4>',
                        vt, re.S | re.I)
                    if tm:
                        full = _strip_tags(
                            html_lib.unescape(tm.group(1))).strip()
                        if full:
                            n["title"] = full
                            n["category"] = classify(n["title"])
                time.sleep(0.3)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  경기 수원시 장안구 {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_suwon_paldal():
    """수원 팔달구 10개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    동별 bbsplus 보드(tbl_bbs_sub200510 + bd_gubn).
    목록 제목이 '...'으로 잘린 글은 상세 페이지를 직접 가져와 <title>의
    마지막 " > " 뒤(전체 제목)로 바꾼다(영통구 fetch_suwon_yeongtong
    패턴). 목록·상세 가져오기가 간헐적으로 끊기므로 최대 2회 재시도한다."""
    per_dong, status = {}, "ok"
    for dong, bd_gubn in SUWON_PALDAL_DONGS:
        list_url = ("https://paldal.suwon.go.kr/bbsplus/list.asp"
                    f"?code=tbl_bbs_sub200510&bd_gubn={bd_gubn}&mnuflag=")
        src = {"region": f"경기 수원시 팔달구 {dong}", "board": "우리동 소식",
               "kind": "suwon_paldal", "bd_gubn": bd_gubn, "list_url": list_url}
        html_text, st = None, ""
        for _try in range(2):
            html_text, st = fetch_html(list_url, timeout=25)
            if html_text is not None:
                break
            if _try < 1:
                time.sleep(1.0)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  경기 수원시 팔달구 {dong}: {st} notices=0")
            continue
        items = parse_suwon_paldal(html_text, src)
        for n in items:
            if n.pop("_truncated", False):
                vt = None
                for _try in range(2):
                    vt, vst = fetch_html(n["url"], timeout=25)
                    if vt is not None:
                        break
                    if _try < 1:
                        time.sleep(1.0)
                if vt is not None:
                    tm = re.search(r"<title>(.*?)</title>", vt, re.S | re.I)
                    if tm:
                        full = html_lib.unescape(tm.group(1)).strip()
                        if " > " in full:
                            full = full.rsplit(" > ", 1)[-1]
                        full = re.sub(r"\s*게시물 상세보기\s*$", "",
                                      full).strip()
                        if full.startswith(dong):
                            full = full[len(dong):].strip()
                        if full:
                            n["title"] = full
                            n["category"] = classify(n["title"])
                time.sleep(0.3)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  경기 수원시 팔달구 {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_michuhol():
    """인천 미추홀구 21개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    2026-12-10 수집 시점 www.michuhol.go.kr이 빈 응답이라 실패 시도가
    1회당 10~20초씩 걸린다. 그래서 첫 동으로 1회만 프로브하고, 프로브가
    실패하면 21개 동을 전부 재시도 없이 건너뛴다(빈 리스트, 호출자가
    기존 소식을 유지 — 신규 동이라 0건으로 남는다). 프로브가 성공하면
    동별로 최대 2회까지 재시도한다."""
    per_dong, status = {}, "ok"
    probe_url = ("https://www.michuhol.go.kr/dongoffice/board/list.do"
                 "?board_code=board_78&dept_sq=287")
    probe_html, probe_st = fetch_html(probe_url, timeout=15)
    if probe_html is None:
        status = probe_st
        for dong, _dept_sq in MICHUHOL_DONGS:
            per_dong[dong] = []
            print(f"  인천 미추홀구 {dong}: {probe_st} (site probe failed) notices=0")
        return per_dong, status
    for dong, dept_sq in MICHUHOL_DONGS:
        list_url = ("https://www.michuhol.go.kr/dongoffice/board/list.do"
                    f"?board_code=board_78&dept_sq={dept_sq}")
        src = {"region": f"인천 미추홀구 {dong}", "board": "동네소식",
               "kind": "michuhol", "dept_sq": dept_sq, "list_url": list_url}
        html_text, st = None, ""
        for _try in range(2):
            html_text, st = fetch_html(list_url, timeout=20)
            if html_text is not None:
                break
            if _try < 1:
                time.sleep(1.0)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  인천 미추홀구 {dong}: {st} notices=0")
            continue
        items = parse_michuhol(html_text, src)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  인천 미추홀구 {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_seohae():
    """인천 서해구 16개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    [공지] 고정행을 제외하면 1페이지 일반글이 10건에 못 미칠 수 있어
    pgno=1~2를 합쳐 날짜순 상위 10건을 채운다."""
    per_dong, status = {}, "ok"
    for dong, code in SEOHAE_DONGS:
        list_url = ("https://www.seohae.go.kr/open_content/dong/bbs/bbsMsgList.do"
                    f"?cate1={code}&bcd=dongnotice&dong={code}&pgno=1")
        src = {"region": f"인천 서해구 {dong}", "board": "동소식",
               "kind": "seohae", "dong_code": code, "list_url": list_url}
        items = []
        for pgno in (1, 2):
            page_url = ("https://www.seohae.go.kr/open_content/dong/bbs/bbsMsgList.do"
                        f"?cate1={code}&bcd=dongnotice&dong={code}&pgno={pgno}")
            html_text, st = fetch_html(page_url, timeout=25)
            if html_text is None:
                status = st
                break
            page_items = parse_seohae(html_text, src)
            if not page_items:
                break
            items.extend(page_items)
            if len(items) >= 10:
                break
            time.sleep(0.3)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  인천 서해구 {dong}: {status if items else st} "
              f"notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_yongin_giheung():
    """용인 기흥구 15개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    동별 페이지가 간헐적으로 548바이트 오류 페이지("일시적인 오류가
    발생하였습니다", HTTP 200)를 반환하므로 오류 페이지·빈 결과면
    최대 3회 재시도한다."""
    per_dong, status = {}, "ok"
    for dong, xx in YONGIN_GIHEUNG_DONGS:
        list_url = f"https://www.giheunggu.go.kr/_lmth/06_dong/dong_{xx}03.asp"
        src = {"region": f"경기 용인시 기흥구 {dong}", "board": "우리동 소식",
               "kind": "yongin_giheung", "dong_code": xx, "list_url": list_url}
        items, st = [], ""
        for _try in range(3):
            html_text, st = fetch_html(list_url, timeout=25)
            if html_text is None:
                break
            if "일시적인 오류" in html_text:
                st = "fetch_failed:temp_error_page"
                html_text = None
                if _try < 2:
                    time.sleep(1.0)
                continue
            items = parse_yongin_giheung(html_text, src)
            if items:
                break
            if _try < 2:
                time.sleep(1.0)
        if html_text is None and not items:
            status = st
            per_dong[dong] = []
            print(f"  경기 용인시 기흥구 {dong}: {st} notices=0")
            continue
        for n in items:
            if n.pop("_truncated", False):
                vt, vst = fetch_html(n["url"], timeout=25)
                if vt is not None:
                    # 상세 페이지 <div class="view"> 안
                    # <div class="title">전체 제목</div> 에 전체 제목이 있다.
                    # (<title>은 '우리동 소식 - 기흥구청'으로 고정이라 쓸 수 없다.)
                    tm = re.search(
                        r'<div class="view">.*?<div class="title">(.*?)</div>',
                        vt, re.S | re.I)
                    if tm:
                        full = _strip_tags(
                            html_lib.unescape(tm.group(1))).strip()
                        if full:
                            n["title"] = full
                            n["category"] = classify(n["title"])
                time.sleep(0.3)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  경기 용인시 기흥구 {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_yongin_suji():
    """용인 수지구 11개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    사이트가 EUC-KR이라 _fetch_euckr 경유. 작성자 열 필터와 고정 공지
    제외는 파서(parse_yongin_suji)에서 처리한다."""
    per_dong, status = {}, "ok"
    for dong, xx in YONGIN_SUJI_DONGS:
        list_url = f"https://www.sujigu.go.kr/lmth/06center{xx}03.asp"
        src = {"region": f"경기 용인시 수지구 {dong}", "board": "동소식",
               "kind": "yongin_suji", "dong_code": xx, "dong": dong,
               "list_url": list_url}
        html_text, st = _fetch_euckr(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  경기 용인시 수지구 {dong}: {st} notices=0")
            continue
        items = parse_yongin_suji(html_text, src)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  경기 용인시 수지구 {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


# ---------------------------------------------------------------- v0.15
GOYANG_LIST_URL = ("https://www.goyang.go.kr/dong/user/bbs/BD_selectBbsList.do"
                    "?q_bbsCode=1071")
HWASEONG_LIST_URL = ("https://www.hscity.go.kr/town/user/bbs/BD_selectBbsList.do"
                     "?q_bbsCode=1048")


def fetch_goyang(gu, dongs):
    """고양시 한 구(덕양·일산동·일산서)의 동들을 돌아 {dong: [notices]}와
    상태를 돌려준다. 통합 보드 1개에 q_clCode 필터를 건다. 동별 목록이
    10건 미만이면 다음 페이지(q_currPage)까지 최대 5페이지 본다."""
    per_dong, status = {}, "ok"
    for dong, cl in dongs:
        list_url = f"{GOYANG_LIST_URL}&q_clCode={cl}"
        src = {"region": f"{gu} {dong}", "board": "동행정복지센터공지",
               "kind": "goyang", "dong": dong, "list_url": list_url,
               "q_clCode": cl}
        items, seen, st = [], set(), "ok"
        for page in range(1, 6):
            if len(items) >= 10:
                break
            url = list_url + (f"&q_currPage={page}" if page > 1 else "")
            html_text, st = fetch_html(url, timeout=25)
            if html_text is None:
                break
            got = parse_goyang(html_text, src)
            new = [n for n in got if n["url"] not in seen]
            for n in new:
                seen.add(n["url"])
            items.extend(new)
            time.sleep(0.3)
            if len(got) < 10:
                break
        if not items and st != "ok":
            status = st
            per_dong[dong] = []
            print(f"  {gu} {dong}: {st} notices=0")
            continue
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  {gu} {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_hwaseong():
    """화성시 16개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    통합 보드 1개에 q_deptCode 필터를 건다. 동별 목록이 10건 미만이면
    2페이지까지 본다."""
    gu = "경기 화성시"
    per_dong, status = {}, "ok"
    for dong, code in HWASEONG_DONGS:
        list_url = f"{HWASEONG_LIST_URL}&q_deptCode={code}"
        src = {"region": f"{gu} {dong}", "board": "우리마을새소식",
               "kind": "hwaseong", "dong": dong, "list_url": list_url,
               "dept_code": code}
        items, seen, st = [], set(), "ok"
        for page in range(1, 3):
            if len(items) >= 10:
                break
            url = list_url + (f"&q_currPage={page}" if page > 1 else "")
            html_text, st = fetch_html(url, timeout=25)
            if html_text is None:
                break
            got = parse_hwaseong(html_text, src)
            new = [n for n in got if n["url"] not in seen]
            for n in new:
                seen.add(n["url"])
            items.extend(new)
            time.sleep(0.3)
            if len(got) < 10:
                break
        if not items and st != "ok":
            status = st
            per_dong[dong] = []
            print(f"  {gu} {dong}: {st} notices=0")
            continue
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  {gu} {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_ansan(gu, gu_path, dongs):
    """안산시 한 구(상록·단원)의 동들을 돌아 {dong: [notices]}와 상태를
    돌려준다. 동별 보드는 selectPageListBbs.do?bbs_code=<D코드>이다."""
    per_dong, status = {}, "ok"
    for dong, code in dongs:
        list_url = (f"https://www.ansan.go.kr/{gu_path}/common/bbs/"
                    f"selectPageListBbs.do?bbs_code={code}")
        src = {"region": f"{gu} {dong}", "board": "우리동 소식",
               "kind": "ansan", "dong": dong, "list_url": list_url,
               "bbs_code": code, "gu_path": gu_path}
        html_text, st = fetch_html(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  {gu} {dong}: {st} notices=0")
            continue
        items = parse_ansan(html_text, src)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  {gu} {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_pyeongtaek():
    """평택시 17개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    공통게시판 bcIdx=41 + 동별 mid이다."""
    gu = "경기 평택시"
    per_dong, status = {}, "ok"
    for dong, mid in PYEONGTAEK_DONGS:
        list_url = (f"https://www.pyeongtaek.go.kr/org/board/post/list.do"
                    f"?bcIdx=41&mid={mid}")
        src = {"region": f"{gu} {dong}", "board": "공지사항",
               "kind": "pyeongtaek", "dong": dong, "list_url": list_url,
               "mid": mid}
        html_text, st = fetch_html(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  {gu} {dong}: {st} notices=0")
            continue
        items = parse_pyeongtaek(html_text, src)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  {gu} {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_bucheon(gu, host, boardid, menu_prefix, dongs):
    """부천시 한 구(원미·소사·오정)의 동들을 돌아 {dong: [notices]}와
    상태를 돌려준다. 동별 basicboard(list)?boardid=..&boardtypeid=..&menuid=..
    이다. 페이지 <title>에 해당 동명이 없으면 매핑 불일치로 0건 처리한다."""
    per_dong, status = {}, "ok"
    for dong, boardtypeid, nn in dongs:
        menuid = f"{menu_prefix}{nn}005001"
        list_url = (
            f"https://{host}.bucheon.go.kr/site/program/board/basicboard/list"
            f"?boardid={boardid}&boardtypeid={boardtypeid}&menuid={menuid}"
            f"&pagesize=10")
        src = {"region": f"{gu} {dong}", "board": "동소식",
               "kind": "bucheon", "dong": dong, "list_url": list_url,
               "boardid": boardid, "boardtypeid": boardtypeid,
               "menuid": menuid}
        html_text, st = fetch_html(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  {gu} {dong}: {st} notices=0")
            continue
        title_m = re.search(r"<title>(.*?)</title>", html_text, re.S | re.I)
        page_title = _strip_tags(title_m.group(1)) if title_m else ""
        if dong not in page_title:
            status = "verify_failed:title_mismatch"
            per_dong[dong] = []
            print(f"  {gu} {dong}: verify_failed:title_mismatch "
                  f"title={page_title!r} notices=0")
            continue
        items = parse_bucheon(html_text, src)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  {gu} {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_yeonsu():
    """인천 연수구 15개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    동별 서브사이트 .asp 보드 dong/sub/dongnews.asp?dong_idx=<N>이다."""
    gu = "인천 연수구"
    per_dong, status = {}, "ok"
    for dong, idx in YEONSU_DONGS:
        list_url = f"https://www.yeonsu.go.kr/dong/sub/dongnews.asp?dong_idx={idx}"
        src = {"region": f"{gu} {dong}", "board": "동소식",
               "kind": "yeonsu", "dong": dong, "list_url": list_url,
               "dong_idx": idx}
        html_text, st = fetch_html(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  {gu} {dong}: {st} notices=0")
            continue
        items = parse_yeonsu(html_text, src)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  {gu} {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_jemulpo():
    """인천 제물포구 18개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    JSP notice.jsp + bcd=notice(연안동만 bbsMsgList.do)이다."""
    gu = "인천 제물포구"
    per_dong, status = {}, "ok"
    for dong, code, pattern in JEMULPO_DONGS:
        if pattern == "notice.jsp":
            list_url = f"https://www.jemulpo.go.kr/dong/sub/notice.jsp?dong={code}"
        else:
            list_url = ("https://www.jemulpo.go.kr/dong/bbs/bbsMsgList.do"
                        f"?bcd=notice&dong={code}")
        src = {"region": f"{gu} {dong}", "board": "공지사항",
               "kind": "jemulpo", "dong": dong, "list_url": list_url,
               "dong_code": code, "pattern": pattern}
        html_text, st = fetch_html(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  {gu} {dong}: {st} notices=0")
            continue
        items = parse_jemulpo(html_text, src)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  {gu} {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def fetch_yeongjong():
    """인천 영종구 6개 동을 돌아 {dong: [notices]}와 상태를 돌려준다.
    pst/list.do + pst_id=dong_tidings&dong_sn=<N>이다."""
    gu = "인천 영종구"
    per_dong, status = {}, "ok"
    for dong, sn in YEONGJONG_DONGS:
        list_url = ("https://www.yeongjong.go.kr/dong/pst/list.do"
                    f"?pst_id=dong_tidings&dong_sn={sn}")
        src = {"region": f"{gu} {dong}", "board": "우리동 소식",
               "kind": "yeongjong", "dong": dong, "list_url": list_url,
               "dong_sn": sn}
        html_text, st = fetch_html(list_url, timeout=25)
        if html_text is None:
            status = st
            per_dong[dong] = []
            print(f"  {gu} {dong}: {st} notices=0")
            continue
        items = parse_yeongjong(html_text, src)
        items.sort(key=lambda n: n.get("date", ""), reverse=True)
        per_dong[dong] = items[:10]
        print(f"  {gu} {dong}: ok notices={len(per_dong[dong])}")
        time.sleep(0.3)
    return per_dong, status


def _norm_dong_name(name: str) -> str:
    """노원구 동명 표기 정규화: 공백·'.'·'·'를 통일한다. '상계3.4동' → '상계3·4동'."""
    n = re.sub(r"\s+", "", name or "")
    n = n.replace(".", "·")
    return n


def parse_nowon_page(html_text: str):
    """노원구 통합 게시판 1페이지. 행 단위로 (담당부서, 제목, 날짜, URL)을 뽑는다.
    날짜는 목록에 비어 있는 경우가 많아 q_bbscttSn 앞 8자리(YYYYMMDD)에서 파생한다.
    담당부서가 노원구 동명이 아닌 행(구청 부서 글)은 제외한다."""
    items = []
    for row in _tr_rows(html_text):
        if _is_fixed_row(row):
            continue
        m = re.search(
            r'<a[^>]*href="BD_selectBbs\.do\?q_bbsCode=1103(?:&amp;|&)q_bbscttSn=(\d+)"[^>]*>(.*?)</a>',
            row, re.S | re.I)
        if not m:
            continue
        sn, atitle = m.group(1), m.group(2)
        title = _clean_title(atitle)
        # 제목 끝의 '등'은 한 게시글 안에 복수 소식이 묶였다는 뜻이라 떼고 기록한다.
        title = re.sub(r"\s+등$", "", title)
        if not title:
            continue
        cells = _td_cells(row)
        dept = _strip_tags(cells[2]) if len(cells) > 2 else ""
        dong = _norm_dong_name(dept)
        if dong not in NOWON_DONGS:
            continue
        if len(sn) < 8 or not sn[:8].isdigit():
            continue
        date = f"{sn[0:4]}-{sn[4:6]}-{sn[6:8]}"
        url = (f"https://www.nowon.kr/www/user/bbs/BD_selectBbs.do"
               f"?q_bbsCode=1103&q_bbscttSn={sn}")
        items.append({"dong": dong, "title": title, "date": date, "url": url, "sn": sn})
    return items


def fetch_nowon(max_pages: int = 30):
    """노원구 통합 게시판을 페이지 순회하며 동별 최신 10개씩 모은다.
    모든 동이 10개를 채우면 조기 종료한다. 페이지 한 번의 일시적 실패에는
    3번까지 재시도하고, 그래도 안 되면 다음 페이지로 넘어간다(3페이지 연속
    실패하면 중단 — 성공하면 연속 실패 카운터가 초기화된다). 스캔이 끝난 뒤
    실패한 페이지는 한 번 더 재시도한다. {dong: [notices]}와 상태를 돌려준다.
    실패 페이지가 있으면 status는 'ok'가 아니라 partial로 기록한다."""
    per_dong = {d: [] for d in NOWON_DONGS}
    seen_sn = set()
    status = "ok"
    pages = 0
    failed_pages = []
    consec_failed = 0

    def _scan_page(page):
        url = f"{NOWON_LIST_URL}&q_currPage={page}"
        html_text, st = None, ""
        for _attempt in range(3):
            html_text, st = fetch_html(url, timeout=25)
            if html_text is not None:
                break
            time.sleep(1)
        if html_text is None:
            return None, st
        for item in parse_nowon_page(html_text):
            if item["sn"] in seen_sn:
                continue
            seen_sn.add(item["sn"])
            if len(per_dong[item["dong"]]) >= 10:
                continue
            per_dong[item["dong"]].append(_notice(
                f"서울 노원구 {item['dong']}", "부서·동 소식",
                item["title"], item["date"], item["url"]))
        return True, "ok"

    for page in range(1, max_pages + 1):
        pages = page
        got, st = _scan_page(page)
        if got is None:
            status = st
            failed_pages.append(page)
            consec_failed += 1
            if consec_failed >= 3:
                break
            continue
        consec_failed = 0
        if all(len(v) >= 10 for v in per_dong.values()):
            break
    # 실패 페이지는 스캔 종료 후 한 번 더 재시도한다.
    for page in list(failed_pages):
        got, st = _scan_page(page)
        if got is not None:
            failed_pages.remove(page)
    notices = {}
    for dong, lst in per_dong.items():
        lst.sort(key=lambda n: n.get("date", ""), reverse=True)
        notices[dong] = lst[:10]
    if failed_pages:
        status = (f"partial:pages={pages}/{max_pages},"
                  f"failed_pages={failed_pages}")
    else:
        status = "ok"
    print(f"  nowon: pages={pages} status={status}")
    return notices, status


LIST_PARSERS = {
    "bbs": parse_bbs_list,
    "gwanak": parse_gwanak,
    "gangdong": parse_gangdong,
    "sejong": parse_sejong,
    "donggu": parse_donggu,
    "paju": parse_paju,
    "icheon": parse_icheon,
    "jongno": parse_jongno,
    "jongno_dong": parse_jongno_dong,
    "mapo": parse_mapo,
    "gangnam": parse_gangnam,
    "junggu": parse_junggu_dong_list,
    "jungnang": parse_jungnang,
    "gangseo": parse_gangseo,
    "suwon_gwonseon": parse_suwon_gwonseon,
    "suwon_yeongtong": parse_suwon_yeongtong,
    "michuhol": parse_michuhol,
    "seohae": parse_seohae,
    "yongin_giheung": parse_yongin_giheung,
    "yongin_suji": parse_yongin_suji,
    "goyang": parse_goyang,
    "hwaseong": parse_hwaseong,
    "ansan": parse_ansan,
    "pyeongtaek": parse_pyeongtaek,
    "bucheon": parse_bucheon,
    "yeonsu": parse_yeonsu,
    "jemulpo": parse_jemulpo,
    "yeongjong": parse_yeongjong,
}


def fetch_list(src: dict, timeout: int = 25):
    attempts = max(1, src.get("retries", 1))
    html_text, status = None, ""
    for _try in range(attempts):
        html_text, status = fetch_html(src["list_url"], timeout=timeout)
        if html_text is not None:
            break
        if _try < attempts - 1:
            time.sleep(0.8)
    if html_text is None:
        return [], {"region": src["region"], "source": src["board"],
                    "status": status, "url": src["list_url"],
                    "note": "목록 가져오기가 실패했다. 기존 소식을 유지한다."}
    try:
        notices = LIST_PARSERS[src["kind"]](html_text, src)
    except Exception as e:
        return [], {"region": src["region"], "source": src["board"],
                    "status": f"parse_failed:{type(e).__name__}", "url": src["list_url"]}
    # 목록 순서는 게시판마다 어긋날 수 있어(예: 마포구 첫 행이 08-24) 날짜 내림차순으로 정리한다.
    notices.sort(key=lambda n: n.get("date", ""), reverse=True)
    return notices, {"region": src["region"], "source": src["board"],
                     "status": "ok", "url": src["list_url"], "count": len(notices)}


def _norm_url(url):
    """URL 정규화: 빈 값인 쿼리 파라미터를 버리고 나머지를 정렬한다.
    같은 글의 상세 URL이 수집 경로마다 쿼리 길이가 달라지는 경우
    (예: 강서구 fragment의 긴 쿼리
    ?srchCtgry=&srchStdg=STDG_9&curPage=&srchKey=&srchText=&srchBeginDt=&srchEndDt=
    vs 라이브의 짧은 쿼리 ?srchCtgry=&srchStdg=STDG_9)를 같은 키로 묶는다.
    값이 있는 파라미터(예: 종로구 nttId, 노원구 q_bbscttSn)는 그대로 두어
    같은 제목·날짜의 다른 글은 여전히 구분된다."""
    try:
        from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
        parts = urlsplit(url or "")
        if not parts.query:
            return url
        kept = sorted((k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if v != "")
        return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(kept), ""))
    except Exception:
        return url


def _merge_key(n):
    """합집합 중복 판정 키. detail-kind(또는 url_kind 없음)는 URL만으로 판정해
    기존 동작을 그대로 유지한다. list-kind는 동별 10건이 모두 같은 목록 URL을
    공유하므로 (url, title, date) 조합으로 판정한다 — 그렇지 않으면 10건이
    1건으로 뭉개진다. 단, 제목+날짜까지 같은 실제 다른 글(예: 중랑구 면목제4동
    '주민등록 직권조치(거주불명등록) 결과 공고' 2026-08-20 2건,
    망우본동 '주민등록 직권거주불명등록 조치 및 공고' 2026-11-03 2건)은
    이 키로도 1건으로 합쳐진다. 번호 셀까지 구분하려면 파서가 번호도 뽑아야 한다.
    URL은 _norm_url로 정규화한다: 빈 쿼리 파라미터만 다른 같은 글의
    상세 URL(강서구 방화1동 gs101006/325895 긴 쿼리 vs 짧은 쿼리)이
    2건으로 남는 것을 막는다. nttId처럼 값이 있는 파라미터는 그대로라
    같은 제목·날짜의 다른 글(가회동 nttId 258138/258137)은 구분된다."""
    url = _norm_url(n.get("url") or n.get("title", ""))
    if n.get("url_kind") == "list":
        return (url, n.get("title", ""), n.get("date", ""))
    return url


def _norm_title(title):
    """제목의 모든 공백 문자 제거. list 버전과 detail 버전 간 표기 차이
    (예: 강서구 '[화곡6동] [제1012호] ...' vs '[화곡6동][제1012호] ...',
    ']' 뒤 공백 하나 차이)만으로 같은 글이 달라 보이지 않게 한다."""
    return "".join((title or "").split())


def _cross_kind_key(n):
    """교차 종류 중복 판정 키 (공백 제거 제목, 날짜). 정규화 제목이 비어
    있으면 None을 반환해 이 규칙을 적용하지 않는다."""
    title = _norm_title(n.get("title", ""))
    if not title:
        return None
    return (title, n.get("date", ""))


def _merge_keep_old(new_items, old_items, limit=10):
    """새 수집 결과와 기존 소식을 합집합해 날짜순 상위 limit개로 자른다.
    부분 수집으로 새 건수가 기존보다 적어도 기존 글이 통째로 날아가지 않는다.
    동별 상한 밖으로 밀린 오래된 글은 합집합에서도 잘린다.
    중복 판정은 _merge_key를 쓴다(detail은 URL 기준, list는 url+제목+날짜 기준).
    여기에 교차 종류 규칙이 하나 더 있다: 같은 동 안에서 list-kind 항목과
    detail-kind 항목의 (공백 제거 제목, 날짜)가 같으면 같은 글이므로
    detail 버전을 남기고 list 버전을 버린다. 강서구에서 같은 글이 목록 URL
    버전(list-kind, fragment)과 상세 URL 버전(detail-kind, 라이브 수집)으로
    따로 들어가 200건 중 73개 슬롯이 중복된 문제를 막는다. 이 규칙은
    limit 자르기 전에 적용해 중복 슬롯이 오래된 글을 밀어내지 않게 한다.
    경계: detail끼리는 여전히 URL 기준으로만 판정한다 — 제목+날짜가 같은
    진짜 다른 글(예: 가회동 nttId 258138/258137 2건)은 둘 다 유지된다.
    list끼리도 기존 (url, title, date) 규칙 그대로이다. 한계: 진짜 다른
    글인데 제목+날짜가 같으면 list/detail 쌍은 이 규칙으로 합쳐질 수 있다
    (예: 같은 제목·날짜의 별도 공고가 목록 버전과 상세 버전으로 각각
    들어온 경우). 번호까지 구분하려면 파서가 번호도 뽑아야 한다."""
    by_key = {}
    for n in (old_items or []):
        by_key[_merge_key(n)] = n
    for n in (new_items or []):
        by_key[_merge_key(n)] = n
    merged = list(by_key.values())
    # 교차 종류 중복 제거: detail-kind 항목들의 (정규화 제목, 날짜) 집합을
    # 먼저 만들고, 같은 키를 가진 list-kind 항목만 버린다. detail끼리는
    # 건드리지 않고, url_kind이 없는 항목은 _merge_key와 마찬가지로
    # detail로 취급한다.
    detail_keys = set()
    for n in merged:
        if n.get("url_kind") != "list":
            k = _cross_kind_key(n)
            if k is not None:
                detail_keys.add(k)
    merged = [
        n for n in merged
        if n.get("url_kind") != "list" or _cross_kind_key(n) not in detail_keys
    ]
    merged = sorted(merged, key=lambda n: n.get("date", ""), reverse=True)
    return merged[:limit]


def main() -> int:
    now = datetime.now(KST)
    # --- 성동구 (data.json, 기존 동작 그대로) ---
    old = {}
    if OUT.exists():
        try:
            old = json.loads(OUT.read_text(encoding="utf-8"))
        except Exception:
            old = {}

    notices, rss_status = fetch_rss()
    sources = [rss_status]
    if not notices and old.get("notices"):
        sources = old.get("sources", []) + [rss_status]

    if not os.environ.get("SEOUL_API_KEY", "").strip():
        sources.append({"source": "seoul_reservation", "status": "missing_key",
                        "note": "SEOUL_API_KEY가 없어서 예약 정보를 가져오지 않았다."})
    else:
        sources.append({"source": "seoul_reservation", "status": "not_checked_in_news_mode",
                        "note": "v0.5는 소식 중심이다. 예약은 다음 단계에서 확인한다."})

    final_notices = notices[:20] if notices else old.get("notices", [])

    data = {
        "service": "udong",
        "area": "서울 성동구 성수동 (시범)",
        "generated_at_kst": now.strftime("%Y-%m-%d %H:%M KST"),
        "generated_at": now.isoformat(),
        "sources": sources,
        "notices": final_notices,
        "spots": old.get("spots", []),
        "note": "동네 소식 중심이다. 제목·날짜·원문 링크만 저장하고 본문은 복사하지 않는다. RSS 가져오기가 실패하면 기존 소식을 유지한다.",
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT} notices={len(final_notices)} rss={rss_status['status']}")

    # --- 전국 (data_nationwide.json, 성동구 제외) ---
    old_nw = {}
    if OUT_NATIONWIDE.exists():
        try:
            old_nw = json.loads(OUT_NATIONWIDE.read_text(encoding="utf-8"))
        except Exception:
            old_nw = {}
    old_regions = {r.get("region"): r for r in old_nw.get("regions", [])}

    regions = []
    total = 0
    for feed in FEEDS:
        items, status = fetch_one(feed)
        if items:
            region_notices = items[:10]
        else:
            # 실패 시 기존 소식을 유지하고, 새로 만든 가짜 소식은 넣지 않는다.
            region_notices = old_regions.get(feed["region"], {}).get("notices", [])
        total += len(region_notices)
        entry = {
            "region": feed["region"],
            "board": feed["board"],
            "rss": feed["rss"],
            "list_url": feed.get("list_url", ""),
            "status": status["status"],
            "count": len(region_notices),
            "notices": region_notices,
        }
        if feed.get("board_note"):
            entry["board_note"] = feed["board_note"]
        regions.append(entry)
        print(f"  {feed['region']}: {status['status']} notices={len(region_notices)}")

    for src in LIST_SOURCES:
        items, status = fetch_list(src)
        if items:
            region_notices = items[:10]
        else:
            # 실패 시 기존 소식을 유지하고, 새로 만든 가짜 소식은 넣지 않는다.
            region_notices = old_regions.get(src["region"], {}).get("notices", [])
        total += len(region_notices)
        entry = {
            "region": src["region"],
            "board": src["board"],
            "list_url": src["list_url"],
            "method": "html_list",
            "status": status["status"],
            "count": len(region_notices),
            "notices": region_notices,
        }
        if src.get("board_note"):
            entry["board_note"] = src["board_note"]
        regions.append(entry)
        print(f"  {src['region']}: {status['status']} notices={len(region_notices)}")

    nw = {
        "service": "udong",
        "generated_at_kst": now.strftime("%Y-%m-%d %H:%M KST"),
        "generated_at": now.isoformat(),
        "regions": regions,
        "total_notices": total,
        "excluded": [
            {"region": "경북 구미시",
             "rss": "https://www.gumi.go.kr/portal/rssservice/RssServiceDetail.do?rssId=00000000000000000001",
             "reason": "RSS 주소로 열면 구미시청 HTML 포털이 나오고 RSS 항목이 없다. 브라우저(2026-11-18 14:07 KST)와 서버 직접 가져오기 둘 다 확인했다."},
            {"region": "경기 연천군",
             "list_url": "https://www.yeoncheon.go.kr/www/selectBbsNttList.do?key=4799&bbsNo=220",
             "reason": "목록 가져오기가 안 된다. 서버 직접 가져오기는 연결이 끊기고(RemoteDisconnected), browser.open도 가져오기 실패였다(2026-11-18)."},
            {"region": "경기 안성시",
             "list_url": "https://www.anseong.go.kr/portal/bbs/list.do?ptIdx=16&mId=0501010000",
             "reason": "목록은 파싱되나 상세 링크가 POST 폼 제출 방식이라 GET 주소가 미검증이다. bIdx GET은 타임아웃, idx GET은 '게시판이 삭제되었거나 존재하지 않습니다' 알림만 반환했다(2026-11-18)."},
            {"region": "서울 용산구",
             "list_url": "http://yongsan.go.kr/portal/bbs/B0000041/list.do?menuNo=200228&pageUnit=10&pageIndex=241",
             "reason": "서버 직접 가져오기가 끊기고, 확인된 스냅샷은 66일 전(2026-09-13)이라 최신 목록을 알 수 없다. 주어진 URL은 pageIndex=241이라 2021년 구간을 가리킨다(2026-11-18)."},
            {"region": "서울 중구",
             "list_url": "https://www.junggu.seoul.kr/content.do?cmsid=14231",
             "reason": "서버 직접 가져오기가 끊기고, browser.open 스냅샷으로는 제목·날짜만 보이고 개별 글의 cid가 노출되지 않아 원문 URL을 확정할 수 없다(2026-11-18)."},
        ],
        "note": "동네 소식 중심이다. 제목·날짜·원문 링크만 저장하고 본문은 복사하지 않는다. 한 지역 가져오기가 실패하면 그 지역의 기존 소식을 유지한다. 성동구는 data.json에 따로 있다.",
    }
    OUT_NATIONWIDE.write_text(json.dumps(nw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT_NATIONWIDE} regions={len(regions)} total_notices={total}")

    # --- 동 행정복지센터 (data_dong.json, v0.8) ---
    old_dong = {}
    if OUT_DONG.exists():
        try:
            old_dong = json.loads(OUT_DONG.read_text(encoding="utf-8"))
        except Exception:
            old_dong = {}
    old_dongs = {}
    for gu in old_dong.get("gus", []):
        for d in gu.get("dongs", []):
            old_dongs[(gu.get("gu"), d.get("dong"))] = d

    gu_map = {}
    dong_total = 0
    for src in dong_sources():
        if src.get("sleep_before"):
            time.sleep(src["sleep_before"])
        items, status = fetch_list(src, timeout=src.get("timeout", 25))
        old_items = old_dongs.get((src["gu"], src["dong"]), {}).get("notices", [])
        if items:
            # 부분 수집으로 기존보다 적게 와도 기존 글을 통째로 버리지 않는다.
            # 새 결과와 기존 소식을 합집합해 날짜순 상위 10개로 자른다.
            dong_notices = _merge_keep_old(items[:10], old_items)
        else:
            # 실패 시 기존 소식을 유지하고, 새로 만든 가짜 소식은 넣지 않는다.
            dong_notices = old_items
        for n in dong_notices:
            n.setdefault("gu", src["gu"])
            n.setdefault("dong", src["dong"])
        dong_total += len(dong_notices)
        entry = {
            "dong": src["dong"],
            "board": src["board"],
            "list_url": src["list_url"],
            "method": "html_list",
            "status": status["status"],
            "count": len(dong_notices),
            "notices": dong_notices,
        }
        if src.get("slug"):
            entry["slug"] = src["slug"]
        if src.get("bbs_no") is not None:
            entry["bbs_no"] = src["bbs_no"]
        if src.get("key") is not None:
            entry["key"] = src["key"]
        if src.get("dept_code"):
            entry["dept_code"] = src["dept_code"]
        if src.get("dong_cd"):
            entry["dong_cd"] = src["dong_cd"]
        if src.get("sub_key"):
            entry["sub_key"] = src["sub_key"]
        if src.get("contents_key"):
            entry["contents_key"] = src["contents_key"]
        if src.get("menu_no"):
            entry["menu_no"] = src["menu_no"]
        if src.get("cb_idx"):
            entry["cb_idx"] = src["cb_idx"]
        if src.get("office"):
            entry["office"] = src["office"]
        if src.get("cmsid"):
            entry["cmsid"] = src["cmsid"]
        if src.get("dept"):
            entry["dept"] = src["dept"]
        # 브라우저 경유로 채운 동(성동구)은 확인 시점·URL 주의사항을 유지한다.
        _old_entry = old_dongs.get((src["gu"], src["dong"]), {})
        for _k in ("note", "url_note", "checked_at_kst", "crawled_at_kst"):
            if _old_entry.get(_k):
                entry[_k] = _old_entry[_k]
        gu_map.setdefault(src["gu"], []).append(entry)
        print(f"  {src['region']}: {status['status']} notices={len(dong_notices)}")

    # --- 노원구 (통합 게시판 1개를 페이지 순회, 동별로 나눔) ---
    nowon_notices, nowon_status = fetch_nowon()
    nowon_entries = []
    for dong in NOWON_DONGS:
        old_items = old_dongs.get(("서울 노원구", dong), {}).get("notices", [])
        items = nowon_notices.get(dong, [])
        if items:
            # 부분 스캔 결과로 통째로 덮지 않는다. 합집합 후 동별 top-10.
            items = _merge_keep_old(items, old_items)
        else:
            items = old_items
        for n in items:
            n.setdefault("gu", "서울 노원구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        nowon_entries.append({
            "dong": dong,
            "board": "부서·동 소식",
            "list_url": NOWON_LIST_URL,
            "method": "html_list",
            "status": nowon_status if items else f"no_items:{nowon_status}",
            "count": len(items),
            "notices": items,
        })
        print(f"  서울 노원구 {dong}: {nowon_status} notices={len(items)}")
    gu_map["서울 노원구"] = nowon_entries

    # --- 광진구 (1~3페이지 합쳐 날짜순 상위 10개) ---
    gwangjin_notices, gwangjin_status = fetch_gwangjin()
    gwangjin_entries = []
    for dong, cd, menu in GWANGJIN_DONGS:
        old_items = old_dongs.get(("서울 광진구", dong), {}).get("notices", [])
        items = gwangjin_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "서울 광진구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        gwangjin_entries.append({
            "dong": dong, "board": "우리마을소식",
            "list_url": f"https://www.gwangjin.go.kr/dong/bbs/B0000127/list.do?menuNo={menu}&dongCd={cd}",
            "method": "html_list",
            "status": gwangjin_status if items else f"no_items:{gwangjin_status}",
            "count": len(items), "notices": items,
            "dong_cd": cd, "menu_no": menu,
        })
    gu_map["서울 광진구"] = gwangjin_entries

    # --- 동작구 (1~3페이지 합쳐 날짜순 상위 10개) ---
    dongjak_notices, dongjak_status = fetch_dongjak()
    dongjak_entries = []
    for dong, cd, menu in DONGJAK_DONGS:
        old_items = old_dongs.get(("서울 동작구", dong), {}).get("notices", [])
        items = dongjak_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "서울 동작구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        dongjak_entries.append({
            "dong": dong, "board": "동네소식",
            "list_url": f"https://www.dongjak.go.kr/dong/bbs/B0000301/list.do?menuNo={menu}&dongCd={cd}",
            "method": "html_list",
            "status": dongjak_status if items else f"no_items:{dongjak_status}",
            "count": len(items), "notices": items,
            "dong_cd": cd, "menu_no": menu,
        })
    gu_map["서울 동작구"] = dongjak_entries

    # --- 서대문구 (EUC-KR, _fetch_euckr 경유) ---
    seodaemun_notices, seodaemun_status = fetch_seodaemun()
    seodaemun_entries = []
    for dong, slug in SEODAEMUN_DONGS:
        old_items = old_dongs.get(("서울 서대문구", dong), {}).get("notices", [])
        items = seodaemun_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "서울 서대문구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        seodaemun_entries.append({
            "dong": dong, "board": "우리동소식",
            "list_url": f"https://www.sdm.go.kr/dong/{slug}/citizen/notice.do",
            "method": "html_list",
            "status": seodaemun_status if items else f"no_items:{seodaemun_status}",
            "count": len(items), "notices": items,
            "slug": slug,
        })
    gu_map["서울 서대문구"] = seodaemun_entries

    # --- 양천구 (동별 cbIdx, 1~2페이지 합쳐 일반글 상위 10개) ---
    yangcheon_notices, yangcheon_status = fetch_yangcheon()
    yangcheon_entries = []
    for dong, slug, cb_idx in YANGCHEON_DONGS:
        old_items = old_dongs.get(("서울 양천구", dong), {}).get("notices", [])
        items = yangcheon_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "서울 양천구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        yangcheon_entries.append({
            "dong": dong, "board": "우리동소식",
            "list_url": (f"https://www.yangcheon.go.kr/site/{slug}/ex/bbs/List.do"
                         f"?cbIdx={cb_idx}"),
            "method": "html_list",
            "status": yangcheon_status if items else f"no_items:{yangcheon_status}",
            "count": len(items), "notices": items,
            "slug": slug, "cb_idx": cb_idx,
        })
    gu_map["서울 양천구"] = yangcheon_entries

    # --- 서초구 (동별 DongList, cbIdx=57 + dongCode) ---
    seocho_notices, seocho_status = fetch_seocho()
    seocho_entries = []
    for dong, code in SEOCHO_DONGS:
        old_items = old_dongs.get(("서울 서초구", dong), {}).get("notices", [])
        items = seocho_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "서울 서초구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        seocho_entries.append({
            "dong": dong, "board": "공지사항",
            "list_url": ("https://www.seocho.go.kr/site/seocho/ex/bbs/DongList.do"
                         f"?cbIdx=57&dongCode={code}"),
            "method": "html_list",
            "status": seocho_status if items else f"no_items:{seocho_status}",
            "count": len(items), "notices": items,
            "dong_code": code,
        })
    gu_map["서울 서초구"] = seocho_entries

    # --- 마포구 (동별 서브사이트 우리동네소식) ---
    mapo_notices, mapo_status = fetch_mapo_dong()
    mapo_entries = []
    for dong, slug in MAPO_DONGS:
        old_items = old_dongs.get(("서울 마포구", dong), {}).get("notices", [])
        items = mapo_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "서울 마포구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        mapo_entries.append({
            "dong": dong, "board": "우리동네소식",
            "list_url": f"https://www.mapo.go.kr/site/{slug}/board/townnews/list",
            "method": "html_list",
            "status": mapo_status if items else f"no_items:{mapo_status}",
            "count": len(items), "notices": items,
            "slug": slug,
        })
    gu_map["서울 마포구"] = mapo_entries

    # --- 도봉구 (동별 bbs.asp) ---
    dobong_notices, dobong_status = fetch_dobong()
    dobong_entries = []
    for dong, code in DOBONG_DONGS:
        old_items = old_dongs.get(("서울 도봉구", dong), {}).get("notices", [])
        items = dobong_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "서울 도봉구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        dobong_entries.append({
            "dong": dong, "board": "동 소식 공지사항",
            "list_url": f"https://www.dobong.go.kr/dong/bbs.asp?code={code}",
            "method": "html_list",
            "status": dobong_status if items else f"no_items:{dobong_status}",
            "count": len(items), "notices": items,
            "code": code,
        })
    gu_map["서울 도봉구"] = dobong_entries

    # --- 강북구 (동별 게시판 B0000199) ---
    gangbuk_notices, gangbuk_status = fetch_gangbuk()
    gangbuk_entries = []
    for dong, dong_cd, menu_no in GANGBUK_DONGS:
        old_items = old_dongs.get(("서울 강북구", dong), {}).get("notices", [])
        items = gangbuk_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "서울 강북구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        gangbuk_entries.append({
            "dong": dong, "board": "우리동소식",
            "list_url": (f"https://gangbuk.go.kr:18000/dong/bbs/B0000199/list.do"
                         f"?menuNo={menu_no}&dongCd={dong_cd}"),
            "method": "html_list",
            "status": gangbuk_status if items else f"no_items:{gangbuk_status}",
            "count": len(items), "notices": items,
            "dong_cd": dong_cd, "menu_no": menu_no,
        })
    gu_map["서울 강북구"] = gangbuk_entries

    # --- 수원 권선구 (동별 bbsplus 보드, 잘린 제목은 상세에서 채움) ---
    gwonseon_notices, gwonseon_status = fetch_suwon_gwonseon()
    gwonseon_entries = []
    for dong, code, dong_param in SUWON_GWONSEON_DONGS:
        old_items = old_dongs.get(("경기 수원시 권선구", dong), {}).get("notices", [])
        items = gwonseon_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 수원시 권선구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        list_url = ("https://ksun.suwon.go.kr/bbsplus/lst.asp?mnuflag="
                    f"&code={code}&skin_div=no")
        if dong_param:
            list_url += f"&dong={urllib.parse.quote(dong_param)}"
        gwonseon_entries.append({
            "dong": dong, "board": "우리동 소식",
            "list_url": list_url,
            "method": "html_list",
            "status": gwonseon_status if items else f"no_items:{gwonseon_status}",
            "count": len(items), "notices": items,
            "code": code,
        })
    gu_map["경기 수원시 권선구"] = gwonseon_entries

    # --- 수원 영통구 (동별 bbsplus 보드 + dong_nm) ---
    yeongtong_notices, yeongtong_status = fetch_suwon_yeongtong()
    yeongtong_entries = []
    for dong, code, dong_nm in SUWON_YEONGTONG_DONGS:
        old_items = old_dongs.get(("경기 수원시 영통구", dong), {}).get("notices", [])
        items = yeongtong_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 수원시 영통구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        yeongtong_entries.append({
            "dong": dong, "board": "동소식",
            "list_url": ("https://yt.suwon.go.kr/_bbsplus/list.asp"
                         f"?code={code}&dong_gubun=Y&dong_div=1&dong_nm={dong_nm}&dong_cn=1"),
            "method": "html_list",
            "status": yeongtong_status if items else f"no_items:{yeongtong_status}",
            "count": len(items), "notices": items,
            "code": code, "dong_nm": dong_nm,
        })
    gu_map["경기 수원시 영통구"] = yeongtong_entries

    # --- 수원 장안구 ('장안소식' 통합 게시판, 작성자 검색으로 동별 분리) ---
    jangan_notices, jangan_status = fetch_suwon_jangan()
    jangan_entries = []
    for dong in SUWON_JANGAN_DONGS:
        old_items = old_dongs.get(("경기 수원시 장안구", dong), {}).get("notices", [])
        items = jangan_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 수원시 장안구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        jangan_entries.append({
            "dong": dong, "board": "장안소식",
            "list_url": ("https://jangan.suwon.go.kr/bbsplus/lst.asp"
                         "?code=tbl_bbs_notice&strSearch_div=writer"
                         f"&strSearch_text={urllib.parse.quote(dong)}&bd_gubn="),
            "method": "html_list",
            "status": jangan_status if items else f"no_items:{jangan_status}",
            "count": len(items), "notices": items,
        })
    gu_map["경기 수원시 장안구"] = jangan_entries

    # --- 수원 팔달구 (동별 bbsplus 보드 tbl_bbs_sub200510 + bd_gubn) ---
    paldal_notices, paldal_status = fetch_suwon_paldal()
    paldal_entries = []
    for dong, bd_gubn in SUWON_PALDAL_DONGS:
        old_items = old_dongs.get(("경기 수원시 팔달구", dong), {}).get("notices", [])
        items = paldal_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 수원시 팔달구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        paldal_entries.append({
            "dong": dong, "board": "우리동 소식",
            "list_url": ("https://paldal.suwon.go.kr/bbsplus/list.asp"
                         f"?code=tbl_bbs_sub200510&bd_gubn={bd_gubn}&mnuflag="),
            "method": "html_list",
            "status": paldal_status if items else f"no_items:{paldal_status}",
            "count": len(items), "notices": items,
            "bd_gubn": bd_gubn,
        })
    gu_map["경기 수원시 팔달구"] = paldal_entries

    # --- 인천 미추홀구 (공용 board_78 + dept_sq) ---
    michuhol_notices, michuhol_status = fetch_michuhol()
    michuhol_entries = []
    for dong, dept_sq in MICHUHOL_DONGS:
        old_items = old_dongs.get(("인천 미추홀구", dong), {}).get("notices", [])
        items = michuhol_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "인천 미추홀구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        michuhol_entries.append({
            "dong": dong, "board": "동네소식",
            "list_url": ("https://www.michuhol.go.kr/dongoffice/board/list.do"
                         f"?board_code=board_78&dept_sq={dept_sq}"),
            "method": "html_list",
            "status": michuhol_status if items else f"no_items:{michuhol_status}",
            "count": len(items), "notices": items,
            "dept_sq": dept_sq,
        })
    gu_map["인천 미추홀구"] = michuhol_entries

    # --- 인천 서해구 (bbsMsgList.do + bcd=dongnotice, 1~2페이지) ---
    seohae_notices, seohae_status = fetch_seohae()
    seohae_entries = []
    for dong, code in SEOHAE_DONGS:
        old_items = old_dongs.get(("인천 서해구", dong), {}).get("notices", [])
        items = seohae_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "인천 서해구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        seohae_entries.append({
            "dong": dong, "board": "동소식",
            "list_url": ("https://www.seohae.go.kr/open_content/dong/bbs/bbsMsgList.do"
                         f"?cate1={code}&bcd=dongnotice&dong={code}&pgno=1"),
            "method": "html_list",
            "status": seohae_status if items else f"no_items:{seohae_status}",
            "count": len(items), "notices": items,
            "dong_code": code,
        })
    gu_map["인천 서해구"] = seohae_entries

    # --- 용인 기흥구 (동별 dong_XX03.asp, 간헐적 오류 재시도) ---
    giheung_notices, giheung_status = fetch_yongin_giheung()
    giheung_entries = []
    for dong, xx in YONGIN_GIHEUNG_DONGS:
        old_items = old_dongs.get(("경기 용인시 기흥구", dong), {}).get("notices", [])
        items = giheung_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 용인시 기흥구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        giheung_entries.append({
            "dong": dong, "board": "우리동 소식",
            "list_url": f"https://www.giheunggu.go.kr/_lmth/06_dong/dong_{xx}03.asp",
            "method": "html_list",
            "status": giheung_status if items else f"no_items:{giheung_status}",
            "count": len(items), "notices": items,
            "dong_code": xx,
        })
    gu_map["경기 용인시 기흥구"] = giheung_entries

    # --- 용인 수지구 (동별 06centerXX03.asp, EUC-KR, 작성자 필터) ---
    suji_notices, suji_status = fetch_yongin_suji()
    suji_entries = []
    for dong, xx in YONGIN_SUJI_DONGS:
        old_items = old_dongs.get(("경기 용인시 수지구", dong), {}).get("notices", [])
        items = suji_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 용인시 수지구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        suji_entries.append({
            "dong": dong, "board": "동소식",
            "list_url": f"https://www.sujigu.go.kr/lmth/06center{xx}03.asp",
            "method": "html_list",
            "status": suji_status if items else f"no_items:{suji_status}",
            "count": len(items), "notices": items,
            "dong_code": xx,
        })
    gu_map["경기 용인시 수지구"] = suji_entries

    # --- 고양시 덕양구 (시청 통합 보드 q_bbsCode=1071 + q_clCode 필터) ---
    goyang_dy_notices, goyang_dy_status = fetch_goyang(
        "경기 고양시 덕양구", GOYANG_DEOGYANG_DONGS)
    goyang_dy_entries = []
    for dong, cl in GOYANG_DEOGYANG_DONGS:
        old_items = old_dongs.get(("경기 고양시 덕양구", dong), {}).get("notices", [])
        items = goyang_dy_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 고양시 덕양구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        goyang_dy_entries.append({
            "dong": dong, "board": "동행정복지센터공지",
            "list_url": f"{GOYANG_LIST_URL}&q_clCode={cl}",
            "method": "html_list",
            "status": goyang_dy_status if items else f"no_items:{goyang_dy_status}",
            "count": len(items), "notices": items,
            "q_clCode": cl,
        })
    gu_map["경기 고양시 덕양구"] = goyang_dy_entries

    # --- 고양시 일산동구 (시청 통합 보드 q_bbsCode=1071 + q_clCode 필터) ---
    goyang_id_notices, goyang_id_status = fetch_goyang(
        "경기 고양시 일산동구", GOYANG_ILSANDONG_DONGS)
    goyang_id_entries = []
    for dong, cl in GOYANG_ILSANDONG_DONGS:
        old_items = old_dongs.get(("경기 고양시 일산동구", dong), {}).get("notices", [])
        items = goyang_id_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 고양시 일산동구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        goyang_id_entries.append({
            "dong": dong, "board": "동행정복지센터공지",
            "list_url": f"{GOYANG_LIST_URL}&q_clCode={cl}",
            "method": "html_list",
            "status": goyang_id_status if items else f"no_items:{goyang_id_status}",
            "count": len(items), "notices": items,
            "q_clCode": cl,
        })
    gu_map["경기 고양시 일산동구"] = goyang_id_entries

    # --- 고양시 일산서구 (시청 통합 보드 q_bbsCode=1071 + q_clCode 필터) ---
    goyang_is_notices, goyang_is_status = fetch_goyang(
        "경기 고양시 일산서구", GOYANG_ILSANSEO_DONGS)
    goyang_is_entries = []
    for dong, cl in GOYANG_ILSANSEO_DONGS:
        old_items = old_dongs.get(("경기 고양시 일산서구", dong), {}).get("notices", [])
        items = goyang_is_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 고양시 일산서구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        goyang_is_entries.append({
            "dong": dong, "board": "동행정복지센터공지",
            "list_url": f"{GOYANG_LIST_URL}&q_clCode={cl}",
            "method": "html_list",
            "status": goyang_is_status if items else f"no_items:{goyang_is_status}",
            "count": len(items), "notices": items,
            "q_clCode": cl,
        })
    gu_map["경기 고양시 일산서구"] = goyang_is_entries

    # --- 화성시 (통합 보드 q_bbsCode=1048 + q_deptCode 필터) ---
    hwaseong_notices, hwaseong_status = fetch_hwaseong()
    hwaseong_entries = []
    for dong, code in HWASEONG_DONGS:
        old_items = old_dongs.get(("경기 화성시", dong), {}).get("notices", [])
        items = hwaseong_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 화성시")
            n.setdefault("dong", dong)
        dong_total += len(items)
        hwaseong_entries.append({
            "dong": dong, "board": "우리마을새소식",
            "list_url": f"{HWASEONG_LIST_URL}&q_deptCode={code}",
            "method": "html_list",
            "status": hwaseong_status if items else f"no_items:{hwaseong_status}",
            "count": len(items), "notices": items,
            "dept_code": code,
        })
    gu_map["경기 화성시"] = hwaseong_entries

    # --- 안산시 상록구 (동별 보드 selectPageListBbs.do + bbs_code) ---
    ansan_sn_notices, ansan_sn_status = fetch_ansan(
        "경기 안산시 상록구", "sangnokgu", ANSAN_SANGNOK_DONGS)
    ansan_sn_entries = []
    for dong, code in ANSAN_SANGNOK_DONGS:
        old_items = old_dongs.get(("경기 안산시 상록구", dong), {}).get("notices", [])
        items = ansan_sn_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 안산시 상록구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        ansan_sn_entries.append({
            "dong": dong, "board": "우리동 소식",
            "list_url": ("https://www.ansan.go.kr/sangnokgu/common/bbs/"
                         f"selectPageListBbs.do?bbs_code={code}"),
            "method": "html_list",
            "status": ansan_sn_status if items else f"no_items:{ansan_sn_status}",
            "count": len(items), "notices": items,
            "bbs_code": code, "gu_path": "sangnokgu",
        })
    gu_map["경기 안산시 상록구"] = ansan_sn_entries

    # --- 안산시 단원구 (동별 보드 selectPageListBbs.do + bbs_code) ---
    ansan_dw_notices, ansan_dw_status = fetch_ansan(
        "경기 안산시 단원구", "danwongu", ANSAN_DANWON_DONGS)
    ansan_dw_entries = []
    for dong, code in ANSAN_DANWON_DONGS:
        old_items = old_dongs.get(("경기 안산시 단원구", dong), {}).get("notices", [])
        items = ansan_dw_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 안산시 단원구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        ansan_dw_entries.append({
            "dong": dong, "board": "우리동 소식",
            "list_url": ("https://www.ansan.go.kr/danwongu/common/bbs/"
                         f"selectPageListBbs.do?bbs_code={code}"),
            "method": "html_list",
            "status": ansan_dw_status if items else f"no_items:{ansan_dw_status}",
            "count": len(items), "notices": items,
            "bbs_code": code, "gu_path": "danwongu",
        })
    gu_map["경기 안산시 단원구"] = ansan_dw_entries

    # --- 평택시 (공통게시판 bcIdx=41 + 동별 mid) ---
    pyeongtaek_notices, pyeongtaek_status = fetch_pyeongtaek()
    pyeongtaek_entries = []
    for dong, mid in PYEONGTAEK_DONGS:
        old_items = old_dongs.get(("경기 평택시", dong), {}).get("notices", [])
        items = pyeongtaek_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 평택시")
            n.setdefault("dong", dong)
        dong_total += len(items)
        pyeongtaek_entries.append({
            "dong": dong, "board": "공지사항",
            "list_url": ("https://www.pyeongtaek.go.kr/org/board/post/list.do"
                         f"?bcIdx=41&mid={mid}"),
            "method": "html_list",
            "status": pyeongtaek_status if items else f"no_items:{pyeongtaek_status}",
            "count": len(items), "notices": items,
            "mid": mid,
        })
    gu_map["경기 평택시"] = pyeongtaek_entries

    # --- 부천시 원미구 (basicboard + boardtypeid·menuid) ---
    bucheon_wm_notices, bucheon_wm_status = fetch_bucheon(
        "경기 부천시 원미구", "wonmi", 1000492, "1700050", BUCHEON_WONMI_DONGS)
    bucheon_wm_entries = []
    for dong, boardtypeid, nn in BUCHEON_WONMI_DONGS:
        old_items = old_dongs.get(("경기 부천시 원미구", dong), {}).get("notices", [])
        items = bucheon_wm_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 부천시 원미구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        menuid = f"1700050{nn}005001"
        bucheon_wm_entries.append({
            "dong": dong, "board": "동소식",
            "list_url": ("https://wonmi.bucheon.go.kr/site/program/board/basicboard/list"
                         f"?boardid=1000492&boardtypeid={boardtypeid}&menuid={menuid}"
                         f"&pagesize=10"),
            "method": "html_list",
            "status": bucheon_wm_status if items else f"no_items:{bucheon_wm_status}",
            "count": len(items), "notices": items,
            "boardid": 1000492, "boardtypeid": boardtypeid, "menuid": menuid,
        })
    gu_map["경기 부천시 원미구"] = bucheon_wm_entries

    # --- 부천시 소사구 (basicboard + boardtypeid·menuid) ---
    bucheon_ss_notices, bucheon_ss_status = fetch_bucheon(
        "경기 부천시 소사구", "sosa", 995445, "1710050", BUCHEON_SOSA_DONGS)
    bucheon_ss_entries = []
    for dong, boardtypeid, nn in BUCHEON_SOSA_DONGS:
        old_items = old_dongs.get(("경기 부천시 소사구", dong), {}).get("notices", [])
        items = bucheon_ss_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 부천시 소사구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        menuid = f"1710050{nn}005001"
        bucheon_ss_entries.append({
            "dong": dong, "board": "동소식",
            "list_url": ("https://sosa.bucheon.go.kr/site/program/board/basicboard/list"
                         f"?boardid=995445&boardtypeid={boardtypeid}&menuid={menuid}"
                         f"&pagesize=10"),
            "method": "html_list",
            "status": bucheon_ss_status if items else f"no_items:{bucheon_ss_status}",
            "count": len(items), "notices": items,
            "boardid": 995445, "boardtypeid": boardtypeid, "menuid": menuid,
        })
    gu_map["경기 부천시 소사구"] = bucheon_ss_entries

    # --- 부천시 오정구 (basicboard + boardtypeid·menuid) ---
    bucheon_oj_notices, bucheon_oj_status = fetch_bucheon(
        "경기 부천시 오정구", "ojeong", 1003213, "1690050", BUCHEON_OJEONG_DONGS)
    bucheon_oj_entries = []
    for dong, boardtypeid, nn in BUCHEON_OJEONG_DONGS:
        old_items = old_dongs.get(("경기 부천시 오정구", dong), {}).get("notices", [])
        items = bucheon_oj_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "경기 부천시 오정구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        menuid = f"1690050{nn}005001"
        bucheon_oj_entries.append({
            "dong": dong, "board": "동소식",
            "list_url": ("https://ojeong.bucheon.go.kr/site/program/board/basicboard/list"
                         f"?boardid=1003213&boardtypeid={boardtypeid}&menuid={menuid}"
                         f"&pagesize=10"),
            "method": "html_list",
            "status": bucheon_oj_status if items else f"no_items:{bucheon_oj_status}",
            "count": len(items), "notices": items,
            "boardid": 1003213, "boardtypeid": boardtypeid, "menuid": menuid,
        })
    gu_map["경기 부천시 오정구"] = bucheon_oj_entries

    # --- 인천 연수구 (동별 .asp 보드 dongnews.asp + dong_idx) ---
    yeonsu_notices, yeonsu_status = fetch_yeonsu()
    yeonsu_entries = []
    for dong, idx in YEONSU_DONGS:
        old_items = old_dongs.get(("인천 연수구", dong), {}).get("notices", [])
        items = yeonsu_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "인천 연수구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        yeonsu_entries.append({
            "dong": dong, "board": "동소식",
            "list_url": f"https://www.yeonsu.go.kr/dong/sub/dongnews.asp?dong_idx={idx}",
            "method": "html_list",
            "status": yeonsu_status if items else f"no_items:{yeonsu_status}",
            "count": len(items), "notices": items,
            "dong_idx": idx,
        })
    gu_map["인천 연수구"] = yeonsu_entries

    # --- 인천 제물포구 (JSP notice.jsp + bcd=notice, 연안동만 bbsMsgList.do) ---
    jemulpo_notices, jemulpo_status = fetch_jemulpo()
    jemulpo_entries = []
    for dong, code, pattern in JEMULPO_DONGS:
        old_items = old_dongs.get(("인천 제물포구", dong), {}).get("notices", [])
        items = jemulpo_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "인천 제물포구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        if pattern == "notice.jsp":
            list_url = f"https://www.jemulpo.go.kr/dong/sub/notice.jsp?dong={code}"
        else:
            list_url = ("https://www.jemulpo.go.kr/dong/bbs/bbsMsgList.do"
                        f"?bcd=notice&dong={code}")
        jemulpo_entries.append({
            "dong": dong, "board": "공지사항",
            "list_url": list_url,
            "method": "html_list",
            "status": jemulpo_status if items else f"no_items:{jemulpo_status}",
            "count": len(items), "notices": items,
            "dong_code": code, "pattern": pattern,
        })
    gu_map["인천 제물포구"] = jemulpo_entries

    # --- 인천 영종구 (pst/list.do + pst_id=dong_tidings & dong_sn) ---
    yeongjong_notices, yeongjong_status = fetch_yeongjong()
    yeongjong_entries = []
    for dong, sn in YEONGJONG_DONGS:
        old_items = old_dongs.get(("인천 영종구", dong), {}).get("notices", [])
        items = yeongjong_notices.get(dong, [])
        items = _merge_keep_old(items, old_items) if items else old_items
        for n in items:
            n.setdefault("gu", "인천 영종구")
            n.setdefault("dong", dong)
        dong_total += len(items)
        yeongjong_entries.append({
            "dong": dong, "board": "우리동 소식",
            "list_url": ("https://www.yeongjong.go.kr/dong/pst/list.do"
                         f"?pst_id=dong_tidings&dong_sn={sn}"),
            "method": "html_list",
            "status": yeongjong_status if items else f"no_items:{yeongjong_status}",
            "count": len(items), "notices": items,
            "dong_sn": sn,
        })
    gu_map["인천 영종구"] = yeongjong_entries

    gus = [{"gu": gu, "dongs": dongs} for gu, dongs in gu_map.items()]
    dong_data = {
        "service": "udong",
        "generated_at_kst": now.strftime("%Y-%m-%d %H:%M KST"),
        "generated_at": now.isoformat(),
        "gus": gus,
        "total_dongs": sum(len(g["dongs"]) for g in gus),
        "total_notices": dong_total,
        "note": ("동 행정복지센터 소식이다. 제목·날짜·원문 링크만 저장하고 본문은 복사하지 않는다. "
                 "한 동 가져오기가 실패하면 그 동의 기존 소식을 유지한다. "
                 "성동구는 이 서버에서 직접 가져오기가 끊겨 브라우저 경유가 필요하다. "
                 "동 소식은 주민등록 공시송달·최고공고 비중이 높아 선별이 필요할 수 있다. "
                 "종로구는 v0.12 파서 연결(통합 게시판 1개 + 담당부서 매핑 17개 동, "
                 "fn_egov_link_page 폼 방식이라 URL 페이지 순회 불가, 브라우저 경유, "
                 "검증 전에는 fragment 데이터가 우선)이고, "
                 "강서구는 v0.12 파서 초안 연결(목록 HTML 구조 미실측, 검증 전에는 "
                 "fragment 데이터가 우선)이며, 용산구는 동 게시판 목록 URL 미확인으로 제외했다. "
                 "v0.13에서 인천·경기 87개 동 추가: 수원 권선구 12개 동·영통구 12개 동"
                 "(bbsplus 동별 보드), 인천 미추홀구 21개 동(board_78 + dept_sq) ·"
                 "서해구 16개 동(bbsMsgList.do + bcd=dongnotice), 용인 기흥구 15개 동 ·"
                 "수지구 11개 동(동별 lmth 보드, 수지는 EUC-KR). 부평구 22개 동은 봇 검사"
                 "페이지로 확인 불가해 제외했다. 미추홀구는 2026-12-10 수집 시점에도"
                 "사이트가 빈 응답이라 해당 동은 0건으로 남는다. "
                 "v0.14에서 수원 장안구 10개 동('장안소식' 통합 게시판 tbl_bbs_notice, "
                 "작성자 검색으로 동별 분리) · 팔달구 10개 동(동별 bbsplus 보드 "
                 "tbl_bbs_sub200510 + bd_gubn) 추가. 미추홀구는 2026-12-10 수집 시점에도"
                 "사이트가 빈 응답이라 0건으로 남는다. 처인구·분당구는 직접 가져오기가 안 돼"
                 "라이브 브라우저 확인이 필요하다."),
    }
    OUT_DONG.write_text(json.dumps(dong_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT_DONG} dongs={dong_data['total_dongs']} total_notices={dong_total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
