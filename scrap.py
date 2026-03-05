# 적절한 버전의 크롬과 크롬드라이버가 필요합니다.
# 콘솔에 아래 내용을 입력해 필요한 모듈을 설치해주세요.
# pip install selenium
# pip install selenium webdriver_manager

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import konlpy
from konlpy.tag import Okt
import time
TIME = 1  # 네트워크 속도가 느릴 경우 대기 시간 조정

options = Options()
# options.add_argument('--headless')  # 브라우저 띄우지 않기
# options.add_argument('--no-sandbox')  # 보안 관련 옵션 끄기
# options.add_argument('--disable-dev-shm-usage')  # 공유 메모리 끄기
# options.add_experimental_option('detach', True)  # 브라우저 꺼지지 않게 하기
service = Service()
browser = webdriver.Chrome(service=service, options=options)

def search_movie():
    print('검색하려는 영화를 입력하세요:')
    keyword = input("> ")

    search_url = f'http://www.cine21.com/search/movie/?query={keyword}'
    browser.get(search_url)
    time.sleep(TIME)

    all_links = browser.find_elements(By.TAG_NAME, "a")
    results = []
    for link in all_links: #제목에 해당하는 문자만 추출
        try:
            href = link.get_attribute('href')
            title = link.text.strip()
            if href and '/movie/info/' in href and title:
                if (title, href) not in results:
                    results.append((title, href))
        except:
            continue

    if not results:
        print(f"\n'{keyword}'의 검색 결과가 없습니다.")
        return None, None

    print(f"\n--- '{keyword}' 검색 결과 ---")
    display_list = results[:10] #상위 10개 항목만
    for i, (title, href) in enumerate(display_list):
        print(f'{i + 1}: {title}')

    print('\n영화를 선택하세요 (숫자 입력):')
    sel = int(input("> "))

    selected_title = display_list[sel - 1][0]
    selected_url = display_list[sel - 1][1]

    print(f"\n[ 선택 완료: {selected_title} ]")
    print(f"URL: {selected_url}")

    return selected_url, selected_title


def get_review(URL, title):
    browser.get(URL)

    print(f"'{title}'의 리뷰를 수집합니다.")

    all_reviews = []
    page_num = 1

    while page_num <= 100:
        review_elems = browser.find_elements(By.CLASS_NAME, "comment")
        count_in_page = 0
        for r in review_elems: #리뷰 내용 추출
            txt = r.text.strip().replace('\n', ' ')
            all_reviews.append(txt)
            count_in_page += 1

        print(f"{page_num}페이지 완료: {count_in_page}개 (누적 {len(all_reviews)}개)")

        try: #페이지 넘기는 작업
            next_page_num = page_num + 1

            try:
                next_btn = browser.find_element(By.LINK_TEXT, str(next_page_num))
            except:
                next_btn = browser.find_element(By.CLASS_NAME, "btn_next")

            browser.execute_script("arguments[0].click();", next_btn)

            page_num += 1
            time.sleep(0.2)

        except Exception:
            print(f"\n리뷰 수집을 완료했습니다. (총 {page_num}페이지)")
            break

    with open('reviews.txt', mode='w', encoding='utf-8') as f:
        for rev in all_reviews:
            f.write(rev + '\n')
    print(f"\n총 {len(all_reviews)}개 리뷰 저장 완료!")


def result():
    try:
        with open('reviews.txt', 'r', encoding='utf-8') as f:
            reviews = f.readlines()

        if not reviews:
            print("분석할 리뷰가 없습니다.")
            return

        from konlpy.tag import Okt
        okt = Okt()

        words = []
        for review in reviews: #명사만 추출
            nouns = okt.nouns(review)
            for n in nouns:
                if len(n) > 1:
                    words.append(n)

        from collections import Counter
        counts = Counter(words)
        final_list = counts.most_common(30)

        print("\n--- 핵심 키워드 TOP 30 ---")
        for i, (word, count) in enumerate(final_list):
            print(f"{i + 1:2d}. {word:10s} ({count}회)")

    except Exception as e:
        print(f"분석 중 오류 발생: {str(e)}")


URL, title = search_movie()
get_review(URL, title)
result()