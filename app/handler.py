from openpyxl import load_workbook, Workbook
from prettytable import PrettyTable
from os import path as ospath
from json import loads

from app.config import OUTPUT_FILE, HTMLDATA_DIR


class Handler:

    def __init__(self, filename, COUNT):
        self.workbook = load_workbook(filename)
        self.sheet = self.workbook.active
        self.headers, self.data = [], []
        self.COUNT = COUNT
        for row in self.sheet.iter_rows(min_row=1, values_only=True):
            if not any(row): break
            if not self.headers:
                self.headers = list(map(lambda x: x.upper(), row))
                if sorted(self.headers) != "COST FROM GROUP ID NAME TO".split():
                    raise EOFError("The table should contain the headers (ID, NAME, COST, GROUP, FROM, TO)")
                continue
            self.data.append({key: value for key, value in zip(self.headers, row)})
        self.points = {}
        for row in self.data:
            if row["FROM"] not in self.points:
                self.points[row["FROM"]] = {row["TO"]: set(str(row["GROUP"]))}
            elif row["TO"] not in self.points[row["FROM"]]:
                self.points[row["FROM"]][row["TO"]] = set(str(row["GROUP"]))
            else: self.points[row["FROM"]][row["TO"]].add(str(row["GROUP"]))

    # def get_points(self):
    #     return set(map(lambda x: x['FROM'], self.data)) | set(map(lambda x: x['TO'], self.data))


    def get_routes(self):
        res = []
        for key, value in self.points.items():
            value = sorted(map(lambda x: [x[0], sorted(list(x[1]))],
                               value.items()), key=lambda x: len(x[1]))
            new_value, count = {}, 0
            while value:
                if len(value[-1][1]) + count <= self.COUNT:
                    station = value.pop()
                    new_value[station[0]] = station[1]
                    count += len(station[1])
                else:
                    if self.COUNT > count:
                        new_value[value[-1][0]] = value[-1][1][:self.COUNT - count]
                        value[-1][1] = value[-1][1][self.COUNT - count:]
                    res.append((key, new_value))
                    new_value, count = {}, 0
            res.append((key, new_value))
        return sorted(res, key=lambda x: -sum(map(len, x[1].values())))


class NewTableHandler:
    def __init__(self, table: PrettyTable, url=None):
        self.workbook = Workbook()
        self.sheet = self.workbook.active
        json = loads(table.get_json_string())
        for row in [json[0]] + table.rows:
            self.sheet.append(row)
        if url is not None:
            self.sheet['F1'].hyperlink = url
            self.sheet['F1'].value = 'Ссылка на Яндекс Карты'
            self.sheet['F1'].style = "Hyperlink"

    def save(self, path):
        if ospath.isdir(path):
            path = ospath.join(path, OUTPUT_FILE)
        elif "." not in ospath.basename(path):
            raise FileNotFoundError("No such directory")
        elif path.endswith(".xlsx"):
            dir = ospath.dirname(path)
            if dir and not ospath.isdir(dir):
                raise FileNotFoundError("No such directory")
        else: raise FileNotFoundError("Incorrect file extension")
        self.workbook.save(path)
        return ospath.abspath(path)


def NewTableJSON():
    with open(ospath.join(HTMLDATA_DIR, "data.json")) as file:
        json_data = loads(file.read())
    workbook = Workbook()
    sheet = workbook.active
    sheet.append("# Тип Адрес Коробки".split())
    for point in json_data["points"]:
        sheet.append([point[x] for x in "id type address boxes".split()])

    sheet['F1'].hyperlink = json_data["url"]
    sheet['F1'].value = 'Ссылка на Яндекс Карты'
    sheet['F1'].style = "Hyperlink"
    workbook.save(ospath.join(HTMLDATA_DIR, OUTPUT_FILE))
