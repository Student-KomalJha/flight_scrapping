# import scrapy
# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.chrome.options import Options
# from selenium.webdriver.chrome.service import Service

# from datetime import datetime
# import time

# from webdriver_manager.chrome import ChromeDriverManager
# from ..items import FlightItem


# class SkyscannerFlightsSpider(scrapy.Spider):
#     name = 'skyscanner_flights'
#     allowed_domains = ['skyscanner.co.in']

#     def __init__(
#         self,
#         origin='DEL',
#         destination='BOM',
#         departure_date='20250125',
#         return_date='20250125',
#         *args,
#         **kwargs
#     ):
#         super().__init__(*args, **kwargs)

#         self.origin = origin
#         self.destination = destination
#         self.departure_date = departure_date
#         self.return_date = return_date

#         self.start_urls = [
#             f'https://www.skyscanner.co.in/transport/flights/'
#             f'{origin}/{destination}/{departure_date}/{return_date}/'
#             f'?adultsv2=1&cabinclass=economy&rtn=1'
#         ]

#         self.setup_selenium()

#     def setup_selenium(self):
#         chrome_options = Options()
#         chrome_options.add_argument('--headless=new')
#         chrome_options.add_argument('--no-sandbox')
#         chrome_options.add_argument('--disable-dev-shm-usage')
#         chrome_options.add_argument('--disable-blink-features=AutomationControlled')
#         chrome_options.add_argument(
#             'user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
#             'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0 Safari/537.36'
#         )

#         service = Service(ChromeDriverManager().install())
#         self.driver = webdriver.Chrome(service=service, options=chrome_options)
#         self.wait = WebDriverWait(self.driver, 25)

#     def parse(self, response):
#         self.logger.info(f'Scraping URL: {response.url}')

#         try:
#             self.driver.get(response.url)
#             time.sleep(8)

#             self.close_popups()

#             self.wait.until(
#                 EC.presence_of_element_located(
#                     (By.CSS_SELECTOR, '[data-testid="flight-card"]')
#                 )
#             )

#             self.scroll_page()

#             flights = self.extract_flights()
#             for flight in flights:
#                 yield flight

#         except Exception as e:
#             self.logger.error(f'Error parsing: {str(e)}')

#         finally:
#             self.driver.quit()

#     def close_popups(self):
#         selectors = [
#             '[aria-label="Close"]',
#             'button[aria-label="Accept cookies"]',
#             'button[title="Close"]'
#         ]
#         for selector in selectors:
#             try:
#                 btn = self.driver.find_element(By.CSS_SELECTOR, selector)
#                 btn.click()
#                 time.sleep(1)
#             except:
#                 pass

#     def scroll_page(self):
#         last_height = self.driver.execute_script(
#             "return document.body.scrollHeight"
#         )

#         for _ in range(3):
#             self.driver.execute_script(
#                 "window.scrollTo(0, document.body.scrollHeight);"
#             )
#             time.sleep(3)

#             new_height = self.driver.execute_script(
#                 "return document.body.scrollHeight"
#             )
#             if new_height == last_height:
#                 break
#             last_height = new_height

#     def extract_flights(self):
#         flights = []

#         cards = self.driver.find_elements(
#             By.CSS_SELECTOR, '[data-testid="flight-card"]'
#         )

#         self.logger.info(f'Found {len(cards)} flight cards')

#         for idx, card in enumerate(cards[:20]):
#             try:
#                 item = FlightItem()

#                 try:
#                     item['airline'] = card.find_element(
#                         By.CSS_SELECTOR, '[data-testid="carrier-logo"]'
#                     ).get_attribute('alt')
#                 except:
#                     item['airline'] = 'N/A'

#                 try:
#                     times = card.find_elements(
#                         By.CSS_SELECTOR, '[data-testid="time"]'
#                     )
#                     item['departure_time'] = times[0].text
#                     item['arrival_time'] = times[1].text
#                 except:
#                     item['departure_time'] = 'N/A'
#                     item['arrival_time'] = 'N/A'

#                 try:
#                     item['duration'] = card.find_element(
#                         By.CSS_SELECTOR, '[data-testid="duration"]'
#                     ).text
#                 except:
#                     item['duration'] = 'N/A'

#                 try:
#                     item['stops'] = card.find_element(
#                         By.CSS_SELECTOR, '[data-testid="stops"]'
#                     ).text
#                 except:
#                     item['stops'] = 'N/A'

#                 try:
#                     item['price'] = card.find_element(
#                         By.CSS_SELECTOR, '[data-testid="price"]'
#                     ).text
#                     item['currency'] = 'INR'
#                 except:
#                     item['price'] = 'N/A'
#                     item['currency'] = 'INR'

#                 item['origin'] = self.origin
#                 item['destination'] = self.destination
#                 item['departure_date'] = self.departure_date
#                 item['return_date'] = self.return_date
#                 item['scraped_at'] = datetime.now().isoformat()
#                 item['url'] = self.driver.current_url
#                 item['flight_number'] = str(idx + 1)

#                 flights.append(item)

#             except Exception as e:
#                 self.logger.error(f'Flight {idx} error: {str(e)}')

#         return flights

        

# ******************************************************
import scrapy
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import os
from datetime import datetime

from webdriver_manager.chrome import ChromeDriverManager
from ..items import FlightItem

try:
    from selenium_stealth import stealth        #Bot detection avoid
except ImportError:
    stealth = None


class SkyscannerFlightsSpider(scrapy.Spider):               
    name = 'skyscanner_flights'
    allowed_domains = []                 # keep empty it can be goes on any domain

    def __init__(                                       #constructor
        self,
        origin='DEL',
        destination='BOM',
        departure_date='260125',                    # ✅ FIXED: proper date format YYMMDD
        return_date='260125',
        *args,
        **kwargs
    ):
        super().__init__(*args, **kwargs)

        self.origin = origin.upper()
        self.destination = destination.upper()
        self.departure_date = departure_date
        self.return_date = return_date

        rtn = '0' if departure_date == return_date else '1'        # same date → one-way  #अलग date → round trip

        # ✅ FIXED: Use .co.in for India, proper URL formatting
        if rtn == '0':
            self.real_flight_url = (                                      #creating dynamic URL  
                f"https://www.skyscanner.co.in/transport/flights/"
                f"{self.origin}/{self.destination}/{self.departure_date}/"
                f"?adultsv2=1&cabinclass=economy&rtn={rtn}"
            )
        else:
            self.real_flight_url = (
                f"https://www.skyscanner.co.in/transport/flights/"
                f"{self.origin}/{self.destination}/{self.departure_date}/{self.return_date}/"
                f"?adultsv2=1&cabinclass=economy&rtn={rtn}"
            )

        self.start_urls = ["https://example.com"]          # dummy URL for start scrapy
        self.driver = None
        self.wait = None

    def setup_selenium(self):                                   #Setup chrome browser
        # ✅ FIXED: Create profile directory if doesn't exist
        profile_dir = r"C:\selenium\chrome-profile"
        os.makedirs(profile_dir, exist_ok=True)
        
        chrome_options = Options()
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--disable-extensions')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # for reducing bot detection
        chrome_options.add_argument(
            'user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        # ✅ FIXED: Safe profile path
        chrome_options.add_argument(f'--user-data-dir={profile_dir}')

        service = Service(ChromeDriverManager().install())

        try:
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")        #Chrome browser open
        except Exception as e:
            self.logger.error(f"Driver error: {e}")
            raise e

        self.wait = WebDriverWait(self.driver, 40)           #Wait setup

        if stealth:
            stealth(
                self.driver,
                languages=["en-US", "en"],
                vendor="Google Inc.",
                platform="Win32",
                webgl_vendor="Intel Inc.",
                renderer="Intel Iris OpenGL Engine",
                fix_hairline=True,
            )

    def start_requests(self):
        """✅ FIXED: Proper Scrapy start_requests"""
        yield scrapy.Request(self.start_urls[0], callback=self.parse)

    def parse(self, response):
        self.logger.info(f"Opening flight page: {self.real_flight_url}")
        self.setup_selenium()

        try:
            self.driver.get(self.real_flight_url)            #flight page open
            time.sleep(10)           #wait for page load

            # ✅ IMPROVED: Better captcha detection
            if any(word in self.driver.page_source.lower() for word in ['captcha', 'verify', 'robot']):
                self.logger.warning("CAPTCHA/Block detected. Manual intervention needed.")
                input("Solve CAPTCHA/block in browser, then press ENTER...")

            self.close_popups()      #popup close manually

            # Wait for flights cards load
            self.wait.until(
                EC.any_of(
                    EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="flight-card"]')),
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'article')),
                    EC.presence_of_element_located((By.CSS_SELECTOR, '.ListItem_wrapper__')),
                    EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="result-card"]'))
                )
            )

            self.scroll_and_load_more()      #scroll for more flights load

            for flight in self.extract_flights():         #extract data
                yield flight

        except TimeoutException:
            self.logger.error("Timeout: flight cards not loaded")
        except Exception as e:
            self.logger.error(f"Error parsing page: {e}")
        finally:
            if self.driver:
                self.driver.quit()
                self.driver = None

    def close_popups(self):
        selectors = [
            'button[aria-label="Accept cookies"]',
            'button[aria-label*="Accept"]',
            '[aria-label="Close"]',
            'button[title="Close"]',
            '[data-testid*="cookie"] button',
            '.CookieBanner_button'
        ]

        for selector in selectors:
            try:
                btn = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                )
                btn.click()
                time.sleep(1)
                break  # Exit after first successful close
            except Exception:
                continue

    def scroll_and_load_more(self):            #infinite scroll
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        
        for i in range(6):
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(4)
            
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                self.logger.info(f"Scroll stopped at attempt {i+1}")
                break
            last_height = new_height

    def extract_flights(self):
        flights = []

        #  Multiple selectors for cards   kunki dynamic websites hai
        card_selectors = [
            '[data-testid="flight-card"]',
            'article',
            '.ListItem_wrapper__',
            '[data-testid="result-card"]',
            '.bui-card'
        ]
        
        cards = []
        for selector in card_selectors:
            try:
                cards = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if cards:
                    self.logger.info(f"Found {len(cards)} flight cards with selector: {selector}")
                    break
            except:
                continue

        for idx, card in enumerate(cards[:20]):
            try:
                item = FlightItem()

                #  Better airline extraction
                try:
                    airline_el = card.find_element(By.CSS_SELECTOR, '[data-testid="carrier-logo"], .carrier-name, .airline')
                    item['airline'] = airline_el.get_attribute('alt') or airline_el.text or 'N/A'
                except:
                    item['airline'] = 'N/A'

                #  times extract departure / arrival
                times = []
                try:
                    time_elements = card.find_elements(By.CSS_SELECTOR, '[data-testid="time"], .time')
                    times = [el.text.strip() for el in time_elements if el.text.strip()]
                except:
                    pass
                
                item['departure_time'] = times[0] if len(times) > 0 else 'N/A'
                item['arrival_time'] = times[1] if len(times) > 1 else 'N/A'

                #  price extract 
                try:
                    price_el = card.find_element(By.CSS_SELECTOR, '[data-testid="price"], .price, [data-testid*="price"]')
                    item['price'] = price_el.text.strip()
                except:
                    item['price'] = 'N/A'

                item['currency'] = 'INR'
                item['origin'] = self.origin
                item['destination'] = self.destination
                item['departure_date'] = self.departure_date
                item['return_date'] = self.return_date
                item['scraped_at'] = datetime.now().isoformat()     #timestamp
                item['url'] = self.driver.current_url
                item['flight_number'] = f"F{idx + 1:02d}"           #unique flight id

                flights.append(item)                                   #append

            except Exception as e:
                self.logger.debug(f"Error extracting flight {idx}: {e}")
                continue

        self.logger.info(f"Successfully extracted {len(flights)} flights")
        return flights