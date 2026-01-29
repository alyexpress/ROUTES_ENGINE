from app.handler import Handler, NewTableHandler
from app.parser import Parser
from app.js_funcs import *
from app.config import IMAGES_DIR, HTMLDATA_DIR

from sys import argv, version_info
from prettytable import PrettyTable
import eel, os


if __name__ == "__main__":
    if len(argv) == 2 and argv[1] in ["test", "--test"]:
        print("Проверка работоспособности приложения...")
        if version_info < (3, 7): raise SystemError("Версия Python устарела")
        import selenium, openpyxl, rich, prettytable
        from selenium import webdriver
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')
        driver = webdriver.Chrome(options=options)
        driver.get("https://google.com")
        driver.quit()
        print("Программа готова к использованию!")
    elif len(argv) == 2 and argv[1] in ["clear", "--clear"]:
        for folder in (IMAGES_DIR, HTMLDATA_DIR):
            for file in os.listdir(folder):
                os.remove(os.path.join(folder, file))
        print("Кэш успешно очищен!")
    elif len(argv) == 2 and argv[1] in ["lite", "--lite"]:
        input_file = input("Входные данные (Путь к Excel файлу): ")
        count = int(input("Сколько коробок может вместить автомобиль: "))
        handler = Handler(input_file, count)
        routes = handler.get_routes()
        parser = Parser(routes, count)
        groups = [[z for y in x.values() for z in y] for _, x in routes][::-1]
        table = PrettyTable("# Тип Адрес Коробки".split())
        table.border, table.align = False, "l"
        table.right_padding_width, coords_route = 4, []
        for i, item in enumerate(parser.queue):
            if type(item) == tuple:
                table.add_row([i + 1, "Точка", item[0], ', '.join(item[1])])
                coords_route.append("%2C".join(parser.coords[item[0]]))
            elif type(item) == str:
                table.add_row([i + 1, "Склад", item, ', '.join(groups.pop())])
                coords_route.append("%2C".join(parser.coords[item]))
        print("", table, sep="\n")
        map_url = "https://yandex.ru/maps/?rtt=auto&rtext=" + "~".join(coords_route)
        print("\nСсылка на Яндекс Карты:", map_url)
        output_file = input("\nУкажите путь для сохранения таблицы: ")
        if output_file:
            new_table = NewTableHandler(table, map_url)
            path = new_table.save(output_file)
            print(f"– Таблица сохранена {path}\n")
        else: print("- Таблица не будет сохранена.\n")

    else:
        eel.init("app")
        eel.start('front/start.html', mode='chrome', position=(120, 80),
                  size=(1700, 800), cmdline_args=['--kiosk'])
