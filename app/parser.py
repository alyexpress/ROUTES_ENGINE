from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException, StaleElementReferenceException

from rich.progress import Progress
from app.config import *
from time import sleep
import logging

class Parser:
    URL = "https://yandex.ru/maps/?mode=routes&rtext=&rtt=auto"
    COUNT = 4

    logging.basicConfig(filename=LOGGING_FILE, level=logging.DEBUG,
        format='%(asctime)s [%(levelname)s]: %(message)s', filemode='w')
    logger = logging.getLogger(PROJECT_NAME)
    if DEBUG_MODE:
        console_handler = logging.StreamHandler()
        formatter = logging.Formatter('[%(levelname)s]: %(message)s')
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    def __init__(self, routes):
        self.logger.info("DEBUG MODE ON, WARNINGS WILL BE DISPLAYED")
        progress = Progress()
        progress.start()
        task = progress.add_task("Обработка данных...", total=len(routes) * 6 - 1)
        self.options = webdriver.ChromeOptions()
        # self.options.add_argument('--headless')
        self.driver = webdriver.Chrome(options=self.options)
        progress.update(task, advance=1)
        self.driver.get(self.URL)
        progress.update(task, advance=1)
        wait = WebDriverWait(self.driver, 15)
        wait_for_a_capcha = WebDriverWait(self.driver, 120)
        fields = wait_for_a_capcha.until(EC.presence_of_element_located(
            (By.CLASS_NAME, "route-point-fields-view__fields")))
        self.driver.execute_script(
            "document.addButton = document.querySelector('.route-form-view__add');" +
            "document.clearButtons = document.getElementsByClassName('input__clear');")
        self.queue, self.coords, remaining_points, count = [], {}, [], 0
        routes_from = list(map(lambda x: x[0], routes))
        for iteration in range(len(routes) * 2 - 1):
            if iteration % 2 == 0:
                points = list(routes[iteration // 2][1].items()) + remaining_points
                addresses = [routes[iteration // 2][0]] + list(map(lambda x: x[0], points))
            else:
                points = remaining_points
                addresses = [routes[iteration // 2 + 1][0]] + list(map(lambda x: x[0], points))
            if self.queue:
                point = self.queue.pop()
                if type(point) is tuple:
                    count += len(point[1])
                    points.insert(0, point)
                    addresses.insert(0, point[0])
                elif type(point) is str:
                    count -= sum(map(len, routes[routes_from.index(point)][1].values()))
                    addresses.insert(0, point)
            while len(addresses) < 4: addresses.append(addresses[-1])
            self.driver.execute_script("document.addButton.click();" * (len(addresses) - 2))
            sleep(0.5)
            progress.update(task, advance=1)
            while True:
                try: inputs = fields.find_elements(By.TAG_NAME, "input")
                except StaleElementReferenceException:
                    self.logger.warning("StaleElementReferenceException")
                    sleep(0.1)
                else: break
            for address, field in zip(addresses, inputs):
                while True:
                    try:
                        field.click()
                        field.send_keys(address)
                        field.send_keys(Keys.RETURN)
                        break
                    except ElementClickInterceptedException:
                        self.logger.warning("ElementClickInterceptedException")
                        sleep(0.2)
            sleep(0.5)
            coords = self.driver.current_url.split("&rtext=")[1].split("&rtt=")[0].split("~")
            for address, coord in zip(addresses, list(map(lambda x: x.split("%2C"), coords))):
                if address not in self.coords.keys(): self.coords[address] = coord
            progress.update(task, advance=1)
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, "route-form-view__optimize"))).click()
            names = {inputs[i].get_attribute('value'): addresses[i] for i in range(len(inputs))}
            self.driver.execute_script("document.querySelectorAll('.route-optimize-banner button')[1].click()")
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, "route-snippet-view")))
            progress.update(task, advance=1)
            queue = []
            for field in inputs:
                address = names[field.get_attribute('value')]
                if address not in queue: queue.append(address)
            if iteration % 2:
                for i in range(len(queue)):
                    if queue[i] in routes_from:
                        count += sum(map(len, routes[routes_from.index(queue[i])][1].values()))
                        self.queue.append(queue[i])
                        remaining_points = []
                        for item in queue[i + 1:] if i + 1 < len(queue) else []:
                            point = [item, []]
                            for p in list(filter(lambda x: x[0] == item, points)):
                                point[1].extend(p[1])
                                points.remove(p)
                            remaining_points.append(tuple(point))
                        break
                    else:
                        point = [queue[i], []]
                        for p in list(filter(lambda x: x[0] == queue[i], points)):
                            point[1].extend(p[1])
                            points.remove(p)
                        self.queue.append(tuple(point))
                        count -= len(point[1])
            else:
                next_count = (sum(map(len, routes[iteration // 2 + 1][1].values()))
                              if iteration < len(routes) * 2 - 2 else -1)
                for item in queue:
                    if item in routes_from:
                        count += sum(map(len, routes[iteration // 2][1].values()))
                        self.queue.append(item)
                    else:
                        point = [item, []]
                        for p in list(filter(lambda x: x[0] == item, points)):
                            point[1].extend(p[1])
                            points.remove(p)
                        self.queue.append(tuple(point))
                        count -= len(point[1])
                        if self.COUNT - count >= next_count >= 0:
                            remaining_points = points.copy()
                            break
            self.driver.execute_script("document.clearButtons[0].click();" * (len(addresses) - 1) + "document.clearButtons[1].click();")
        progress.stop()
        self.driver.quit()
