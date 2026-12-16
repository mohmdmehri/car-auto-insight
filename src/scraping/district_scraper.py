import pandas as pd
import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options


def extract_district(url):
    # options.add_argument('--headless=new')
    options = Options()
    service = Service("/usr/bin/chromedriver")
    driver = webdriver.Chrome(service=service, options=options)
    driver.get(url)
    driver.find_element(
        By.CSS_SELECTOR, "i.kt-icon-keyboard-arrow-left-large-o.kt-stateful__chevron"
    ).click()

    # scrolling down slowly
    dialog_list = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "#multi-select-list-box"))
    )

    stopScrolling = 0
    districts_list = []
    while True:
        stopScrolling += 1
        # 5 * 73 = 365
        driver.execute_script("arguments[0].scrollTop += 365", dialog_list)
        response_text = BeautifulSoup(driver.page_source, "html.parser")
        for row in response_text.find_all(
            "div", "kt-control-row kt-control-row--large kt-control-row--clickable"
        ):
            t = str(row).split(" ")[4].split("=")[1][1:-1]
            if t[0] in [str(i) for i in range(10)]:
                district_title = row.find("p", "kt-control-row__title").text
                district_desc = row.text
                districts_list.append(
                    {"District": district_title, "District Description": district_desc}
                )
        # time.sleep(0.5)
        if stopScrolling > 100:
            break
        time.sleep(0.5)
    driver.quit()
    return pd.DataFrame(districts_list)
