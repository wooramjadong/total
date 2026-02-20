import json
import time
import os
import sys
import random
import pyperclip
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import logging

# 한글 출력을 위한 인코딩 설정
sys.stdout.reconfigure(encoding='utf-8')

class TotalServiceCollector:
    def __init__(self):
        self.logger = self.setup_logger()
        self.config = self.load_config()
        self.secrets = self.load_secrets()
        self.download_dir = os.path.join(os.getcwd(), 'downloads')
        if not os.path.exists(self.download_dir):
            os.makedirs(self.download_dir)

    def setup_logger(self):
        logger = logging.getLogger("TotalAuth")
        # 이미 핸들러가 있다면 추가하지 않음 (중복 로그 방지)
        if logger.handlers:
            return logger
            
        logger.setLevel(logging.INFO)
        
        # 파일 핸들러 (로그 저장용)
        file_handler = logging.FileHandler("execution_log.txt", encoding='utf-8')
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        # 콘솔 핸들러 (화면 출력용)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        return logger

    def load_config(self):
        with open('config.json', 'r', encoding='utf-8') as f:
            return json.load(f)

    def load_secrets(self):
        with open('secrets.json', 'r', encoding='utf-8') as f:
            return json.load(f)

    def human_type(self, element, text):
        try:
            # 태그 확인 및 input 요소 찾기
            target = element
            if element.tag_name.lower() not in ['input', 'textarea']:
                try:
                    target = element.find_element(By.TAG_NAME, "input")
                except:
                    pass
            
            target.click()
            try:
                target.clear()
            except:
                pass
            time.sleep(random.uniform(0.1, 0.3))
            
            self.logger.info(f"Typing: {text}")
            for char in text:
                target.send_keys(char)
                time.sleep(random.uniform(0.05, 0.2)) # 글자마다 랜덤 딜레이
            
            # 입력 후 이벤트 강제 발생
            self.driver.execute_script("arguments[0].dispatchEvent(new Event('input'));", target)
            self.driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", target)
            self.driver.execute_script("arguments[0].dispatchEvent(new Event('blur'));", target)
            time.sleep(random.uniform(0.2, 0.5))
        except Exception as e:
            self.logger.error(f"human_type failed: {e}")

    def safe_input(self, selector, value, name="Input"):
        element = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
        eid = element.get_attribute('id')
        
        # 1. WebSquare API 직접 호출 시도
        try:
            self.logger.info(f"[{name}] Trying WebSquare API for {eid}...")
            self.driver.execute_script(f"var comp = $w.getComponentById('{eid}'); if(comp) {{ comp.setValue('{value}'); }} else {{ throw 'No Component'; }}")
            time.sleep(0.5)
            
            # 값 확인
            curr_val = element.get_attribute('value')
            if curr_val == value:
                self.logger.info(f"[{name}] WebSquare API Success!")
                return True
        except Exception as e:
            self.logger.warning(f"[{name}] WebSquare API Failed: {e}")
        
        # 2. 실패 시 클립보드 복사 & 붙여넣기
        try:
            self.logger.info(f"[{name}] Trying Clipboard Paste...")
            element.click()
            time.sleep(0.2)
            element.send_keys(Keys.CONTROL + "a")
            element.send_keys(Keys.DELETE)
            
            pyperclip.copy(value)
            element.send_keys(Keys.CONTROL + "v")
            time.sleep(0.5)
            
            self.driver.execute_script("arguments[0].dispatchEvent(new Event('blur'));", element)
            
            curr_val = element.get_attribute('value')
            self.logger.info(f"[{name}] Paste Result: '{curr_val}'")
            
            if curr_val == value:
                self.logger.info(f"[{name}] Paste Success!")
                return True
                
        except Exception as e:
            self.logger.error(f"[{name}] Paste Failed: {e}")
            
        return False

    def run(self):
        self.driver = None
        try:
            # 브라우저 초기화
            options = webdriver.ChromeOptions()
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            prefs = {
                "download.default_directory": self.download_dir,
                "download.prompt_for_download": False,
                "download.directory_upgrade": True,
                "safebrowsing.enabled": True,
                "credentials_enable_service": False,
                "profile.password_manager_enabled": False
            }
            options.add_experimental_option("prefs", prefs)
            
            self.driver = webdriver.Chrome(options=options)
            self.driver.maximize_window()
            self.wait = WebDriverWait(self.driver, 15)
            
            self.logger.info(f"Loaded Biz No 1: {self.secrets.get('biz_no_1')}")

            # 1. 사이트 접속
            self.driver.get("https://total.comwel.or.kr/#/")
            main_window = self.driver.current_window_handle
            
            # 2. 로그인 프로세스
            self.logger.info("메인 페이지 진입... 로그인 버튼 찾는 중")
            
            try:
                login_main_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#mf_wfm_content_btnLogin")))
                login_main_btn.click()
                self.logger.info("메인 로그인 버튼 클릭 완료")
                time.sleep(2)
            except Exception as e:
                self.logger.error(f"로그인 버튼 클릭 중 예외 (이미 로그인 페이지?): {e}")

            # 사업자 탭 클릭
            self.logger.info("사업자 탭 선택 시도...")
            try:
                biz_tab = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#mf_wfm_content_tabControl1_tab_tabs2_tabHTML")))
                self.driver.execute_script("arguments[0].click();", biz_tab)
                self.logger.info("사업자 탭 클릭 완료 (JS)")
            except Exception as e:
                self.logger.warning(f"ID로 탭 클릭 실패, 텍스트로 재시도: {e}")
                xpath = "//*[contains(text(), '사업자')]"
                biz_tab = self.driver.find_element(By.XPATH, xpath)
                self.driver.execute_script("arguments[0].click();", biz_tab)
                self.logger.info("사업자 탭 클릭 완료 (XPATH/JS)")
                
            time.sleep(2)
            
            # 사업장 구분 선택
            self.logger.info("사업장 라디오 버튼 선택...")
            try:
                biz_radio = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#mf_wfm_content_u_group_fg_input_0")))
                biz_radio.click()
                time.sleep(0.5)
            except Exception as e:
                 self.logger.error(f"사업장 라디오 버튼 클릭 실패: {e}")

            # 사업자 등록번호 입력
            self.logger.info("사업자 번호 입력 중...")
            self.safe_input("#mf_wfm_content_drno1_1", self.secrets['biz_no_1'], "BizNo 1")
            self.safe_input("#mf_wfm_content_drno1_2", self.secrets['biz_no_2'], "BizNo 2")
            self.safe_input("#mf_wfm_content_drno1_3", self.secrets['biz_no_3'], "BizNo 3")
            
            # 공동인증서 로그인 버튼 클릭
            self.logger.info("공동인증서 로그인 버튼 클릭...")
            login_btn = self.driver.find_element(By.CSS_SELECTOR, "#mf_wfm_content_wq_uuid_591")
            login_btn.click()
            
            # 인증서 팝업 처리
            self.logger.info("인증서 선택 창 대기...")
            hdd_icon = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#xwup_media_hdd")))
            hdd_icon.click()
            time.sleep(1)
            
            # 인증서 암호 입력
            password_input = self.driver.find_element(By.CSS_SELECTOR, "#xwup_certselect_tek_input1")
            password_input.send_keys(self.secrets['cert_password'])
            
            # 확인 버튼
            confirm_btn = self.driver.find_element(By.CSS_SELECTOR, "#xwup_OkButton")
            confirm_btn.click()
            
            self.logger.info("로그인 시도 완료. 팝업 확인 대기 (10초)...")
            time.sleep(10)
            
            # 팝업 닫기
            current_handles = self.driver.window_handles
            if len(current_handles) > 1:
                self.logger.info(f"팝업 창 감지: {len(current_handles)}개. 닫기 시도.")
                for handle in current_handles:
                    if handle != main_window:
                        self.driver.switch_to.window(handle)
                        self.driver.close()
                self.driver.switch_to.window(main_window)
            else:
                self.logger.info("팝업 창 없음.")
                
            # 메뉴 이동 및 데이터 추출
            self.logger.info("메뉴 이동 시작: 정보조회 -> 보험가입정보조회 -> 사업개시사업장현황조회")
            
            try:
                # 메뉴 이동
                menu1 = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#mf_wfm_header_gen_firstGenerator_1_menu1_Label")))
                menu1.click()
                time.sleep(1)
                
                menu2 = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#mf_wfm_header_gen_firstGenerator_1_gen_SecondGenerator_1_menu2_Label")))
                menu2.click()
                time.sleep(1)
                
                menu3 = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#mf_wfm_header_gen_firstGenerator_1_gen_thirdGenerator_1_menu3_Label")))
                menu3.click()
                time.sleep(3)
                
                # 조회 조건 설정
                self.logger.info("보험구분 선택...")
                boheom_opt = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#mf_wfm_content_CboBoheomFg_input_0 > option:nth-child(4)")))
                boheom_opt.click()
                time.sleep(1)
                
                self.logger.info("일괄관리번호 검색...")
                search_btn = self.driver.find_element(By.CSS_SELECTOR, "#mf_wfm_content_btnSaeopjangSearch")
                search_btn.click()
                time.sleep(2)
                
                # 번호조회 팝업
                try:
                    new_handles = self.driver.window_handles
                    if len(new_handles) > 1:
                        self.driver.switch_to.window(new_handles[-1])
                    
                    table_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#mf_wfm_content_WZ0112_P01_wframe_GridMain_button_0_0")))
                    table_btn.click()
                    time.sleep(1)
                    
                    if len(new_handles) > 1:
                        self.driver.switch_to.window(main_window)
                except Exception as e:
                    self.logger.error(f"팝업 선택 실패: {e}")
                
                self.logger.info("상태(정상) 선택...")
                status_opt = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#mf_wfm_content_ComboSaeopGaesiStatus_input_0 > option:nth-child(2)")))
                status_opt.click()
                time.sleep(0.5)
                
                self.logger.info("조회 버튼 클릭...")
                inquiry_btn = self.driver.find_element(By.CSS_SELECTOR, "#mf_wfm_content_Button01")
                inquiry_btn.click()
                time.sleep(3)
                
                # 다운로드 전 파일 목록 확인
                before_files = set(os.listdir(self.download_dir))
                
                # 엑셀 저장
                self.logger.info("엑셀 저장 클릭...")
                excel_btn = self.driver.find_element(By.CSS_SELECTOR, "#mf_wfm_content_wq_uuid_737")
                excel_btn.click()
                
                # 엑셀 암호 팝업
                try:
                    no_pwd_radio = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#mf_wfm_content_excelPwd_popup_wframe_password_enabled_input_1")))
                    no_pwd_radio.click()
                    time.sleep(0.5)
                    popup_confirm_btn = self.driver.find_element(By.CSS_SELECTOR, "#mf_wfm_content_excelPwd_popup_wframe_btn_confirm")
                    popup_confirm_btn.click()
                    self.logger.info("암호 '비적용' 처리 완료")
                except Exception as e:
                    self.logger.warning(f"엑셀 암호 팝업 오류/미발생: {e}")

                self.logger.info("다운로드 완료 대기 중...")
                latest_file = None
                for i in range(30):
                    current_files = set(os.listdir(self.download_dir))
                    new_files = current_files - before_files
                    
                    # .crdownload 나 .tmp 가 아닌 완성된 파일 찾기
                    valid_files = [f for f in new_files if not f.endswith('.crdownload') and not f.endswith('.tmp')]
                    
                    if valid_files:
                        latest_file = os.path.join(self.download_dir, valid_files[0])
                        self.logger.info(f"새로운 파일 다운로드 감지: {latest_file}")
                        time.sleep(2) # 파일 쓰기 완료 대기
                        return latest_file
                    
                    time.sleep(1)
                
                # 시간 내에 새 파일 못 찾았으면 최신 파일 반환 (기존 로직 fallback)
                files = os.listdir(self.download_dir)
                if files:
                    latest_file = max([os.path.join(self.download_dir, f) for f in files], key=os.path.getmtime)
                    self.logger.info(f"새 파일을 감지 못함. 가장 최신 파일 반환: {latest_file}")
                    return latest_file
                else:
                    self.logger.warning("다운로드된 파일을 찾을 수 없습니다.")
                    return None
                    
            except Exception as e:
                self.logger.error(f"데이터 조회/다운로드 오류: {e}")
                self.driver.save_screenshot('scraping_error.png')
                return None

        except Exception as e:
            self.logger.error(f"전체 프로세스 오류: {e}")
            import traceback
            traceback.print_exc()
            self.driver.save_screenshot('error_screenshot.png')
            return None
        finally:
            time.sleep(5)
            if hasattr(self, 'driver') and self.driver:
                self.logger.info("Browser closing...")
                try:
                    self.driver.quit()
                    self.logger.info("Browser closed successfully.")
                except Exception as e:
                    self.logger.warning(f"Error closing browser: {e}")

if __name__ == "__main__":
    collector = TotalServiceCollector()
    file_path = collector.run()
    if file_path:
        print(f"Succees: {file_path}")
    else:
        print("Failed")
