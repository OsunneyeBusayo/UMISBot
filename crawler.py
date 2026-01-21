import os
import time
import re

from selenium import webdriver
from selenium.common import NoSuchElementException
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from colorama import Fore, Style, init

init(autoreset=True)

def log(msg, level="info"):
    colors = {
        "success": Fore.GREEN,
        "warning": Fore.YELLOW,
        "error": Fore.RED,
        "info": Fore.CYAN,
    }
    print(colors.get(level, "") + msg)


class InitCrawler:
    def __init__(self):
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service)
        self.driver.get("https://umis.babcock.edu.ng/babcock/")
        self.actions = ActionChains(self.driver)
        self._stop = False

    # =========================
    # Helper methods
    # =========================

    def wait_for(self, by, value, timeout=10):
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )

    def wait_for_clickable(self, by, value, timeout=10):
        return WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable((by, value))
        )

    def is_clickable(self, by, value, timeout=10):
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable((by, value))
            )
            return True
        except TimeoutException:
            return False

    def extract_page_info(self):
        try:
            time.sleep(1)
            self.wait_for(By.CLASS_NAME, "ui-paging-info")

            element = self.driver.find_element(By.CLASS_NAME, "ui-paging-info")
            text = element.text

            if text == "No records to view":
                return 0, 0

            numbers = re.findall(r"\d+", text)

            if len(numbers) >= 2:
                current_count = int(numbers[-2])
                total_count = int(numbers[-1])
                return current_count, total_count

            print(f"Unexpected format: {text}")
            return None, None

        except Exception as e:
            print(f"Error extracting page info: {e}")
            return None, None

    def selected_cb(self, table_id="jqlist"):
        try:
            return (
                len(
                    self.driver.find_elements(
                        By.XPATH,
                        f'//table[@id="{table_id}"]//input[@type="checkbox" '
                        f'and not(@disabled) and @aria-checked="true"]',
                    )
                )
                > 0
            )
        except Exception:
            return False

    def check_pages(self):
        self.wait_for(By.ID, "sp_1_jqpager", 5)
        element = self.driver.find_element(By.ID, "sp_1_jqpager")
        return int(element.text)

    # =========================
    # Authentication
    # =========================

    def login(self, name, password):
        self.wait_for(By.PARTIAL_LINK_TEXT, "Students", 5).click()

        username_input = self.wait_for(By.ID, "j_username")
        password_input = self.wait_for(By.ID, "j_password")

        username_input.clear()
        password_input.clear()

        username_input.send_keys(name)
        password_input.send_keys(password)
        password_input.send_keys(Keys.ENTER)

    # =========================
    # Registration
    # =========================

    def register(self, meal_plan, hall, chapel):
        self.wait_for(By.XPATH, "//li/a/span[text()='Registration']", 5)

        self.wait_for_clickable(By.XPATH, "//*[@id='sideBarMenuAuth']/li[5]/a").click()
        self.wait_for_clickable(By.XPATH, "//*[@id='menu22']").click()
        self.wait_for_clickable(
            By.XPATH,
            "//*[@id='portletBody']/div/table/tbody/tr[12]/td[2]/button",
            10,
        ).click()

        meal_plan_map = {
            "Off Campus": "jqg_jqlist_1",
            "Breakfast and Lunch": "jqg_jqlist_2",
            "Breakfast and Supper": "jqg_jqlist_3",
            "Lunch and Supper": "jqg_jqlist_4",
            "Breakfast, Lunch and Supper": "jqg_jqlist_5",
        }

        self.wait_for_clickable(By.ID, meal_plan_map[meal_plan]).click()
        self.wait_for_clickable(By.XPATH, '//*[@id="btnAction"]').click()

        time.sleep(2)

        self.wait_for_clickable(By.XPATH, f"//td[@title='{hall}']", 10).click()
        self.wait_for_clickable(By.XPATH, '//*[@id="btnAction"]', 10).click()

        self.wait_for_clickable(By.XPATH, f"//td[@title='{chapel}']", 15).click()
        self.wait_for_clickable(By.XPATH, '//*[@id="btnAction"]', 10).click()

    # =========================
    # Course Registration
    # =========================

    def pick_courses(self, course_codes, courses, group):
        for code in list(course_codes):
            if self._stop:
                print("🛑 Stopping course registration...")
                return
            xpath = (
                f"//tr[td[contains(@title,'{code}') "
                f"or contains(@title,'{courses[code]}')]]"
            )

            try:
                course_element = self.driver.find_element(By.XPATH, xpath)
                course_element.click()

                log(f"✓ Registered {code} ({courses[code]}) in group {group}","success")
                course_codes.remove(code)

                if not course_codes:
                    log("All courses registered successfully!","success")
                    return

            except NoSuchElementException:
                log(f"{courses[code]} not found in page","warning")

            except Exception as e:
                log(e,"warning")

        print()

    def register_courses(self, courses: dict, group):
        self.wait_for_clickable(By.XPATH, '//*[@id="menu24"]').click()
        self.wait_for_clickable(
            By.XPATH, '//*[@id="barazaForm"]/div/div/div[1]/ul/li[2]', 5
        ).click()

        course_codes = list(courses.keys())
        num_of_depts = 63

        def wait_for_grid():
            WebDriverWait(self.driver, 10).until(
                EC.invisibility_of_element_located(
                    (By.CLASS_NAME, "ui-jqgrid-overlay")
                )
            )

        def click_next_page():
            next_btn = self.driver.find_element(By.ID, "next_jqpager")

            if "ui-state-disabled" in next_btn.get_attribute("class"):
                return False

            self.driver.execute_script("arguments[0].click();", next_btn)
            wait_for_grid()
            return True

        for dept in range(1, num_of_depts + 1):
            if self._stop:
                print("🛑 Stopping course registration...")
                return
            if not course_codes:
                log("All courses registered successfully!","success")
                return

            try:
                self.wait_for_clickable(
                    By.XPATH, f'//*[@id="{dept}"]/td[1]/a', 5
                ).click()

                wait_for_grid()
                time.sleep(0.5)

                current, total = self.extract_page_info()
                log(f"Department {dept}: current={current}, total={total}","info")

                if current in (0, None):
                    log(f"Department {dept} is empty, skipping...","info")
                    print()

                    self.wait_for_clickable(
                        By.XPATH,
                        '//*[@id="barazaForm"]/div/div/div[1]/ul/li[2]',
                        5,
                    ).click()
                    wait_for_grid()
                    continue

                pages = self.check_pages()
                log(f"Department {dept} has {pages} page(s)","info")

                self.pick_courses(course_codes, courses, group)

                current_page = 1
                while current_page < pages and course_codes:
                    if self._stop:
                        print("🛑 Stopping course registration...")
                        return
                    if not click_next_page():
                        break

                    current_page += 1
                    self.pick_courses(course_codes, courses, group)

                    self.wait_for_clickable(By.XPATH, '//*[@id="btnAction"]', 10).click()
                    wait_for_grid()

                self.wait_for_clickable(
                    By.XPATH,
                    '//*[@id="barazaForm"]/div/div/div[1]/ul/li[2]',
                    5,
                ).click()

            except Exception as e:
                log(f"Error accessing department {dept}: {e}","error")

        if course_codes:
            log(f"⚠ Warning: Could not register these courses: {course_codes}","error")

    def stop(self):
        log("Stopping","info")
        self._stop = True
        try:
            self.driver.quit()
        except Exception as e:
            log(e,"error")

    def show_result(self):
        self.wait_for_clickable(
            By.XPATH, '//*[@id="sideBarMenuAuth"]/li[6]/a/span[1]'
        ).click()


if __name__ == "__main__":
    bot = InitCrawler()
    bot.login(os.getenv("USERNAME"), os.getenv("PASSWORD"))
    bot.register("Breakfast and Lunch", "Off Campus", "Sapphire Activity Hall")
