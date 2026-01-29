from app.config import HTMLDATA_DIR
from app.handler import Handler, NewTableJSON
from app.parser import Parser
from app.pictures import get_pics

from os.path import join, exists
from json import dump
import eel, base64


@eel.expose
def chooseFile(filename, data, count) -> bool:
    data, path = data.split("base64,")[1], join(HTMLDATA_DIR, filename)
    with open(path, "wb") as file: file.write(base64.b64decode(data))
    handler, parser = Handler(path, int(count)), None
    routes = handler.get_routes()
    for _ in range(3):
        try: parser = Parser(routes, int(count))
        except: continue
        else: break
    if parser is None: raise Exception("Parsing Error")
    get_pics(parser.coords)
    json_data, coords_route = {"points": []}, []
    groups = [[z for y in x.values() for z in y] for _, x in routes][::-1]
    for i, item in enumerate(parser.queue):
        if type(item) == tuple:
            c = "%2C".join(parser.coords[item[0]])
            json_data["points"].append({
                "id": i + 1, "type": "Точка", "address": item[0],
                "boxes": ', '.join(item[1]), "coords": parser.coords[item[0]],
                "url": "https://yandex.ru/maps/?mode=search&text=" + c})
            coords_route.append(c)
        elif type(item) == str:
            c = "%2C".join(parser.coords[item])
            json_data["points"].append({
                "id": i + 1, "type": "Склад", "address": item,
                "boxes": ', '.join(groups.pop()), "coords": parser.coords[item],
                "url": "https://yandex.ru/maps/?mode=search&text=" + c})
            coords_route.append(c)
    json_data["url"] = "https://yandex.ru/maps/?rtt=auto&rtext=" + "~".join(coords_route)
    with open(join(HTMLDATA_DIR, "data.json"), "w", encoding='utf-8') as file:
        dump(json_data, file, ensure_ascii=False, indent=4)
    NewTableJSON()
    return True


@eel.expose
def lastRoute() -> bool:
    return exists(join(HTMLDATA_DIR, "data.json"))