from requests import get
from os.path import exists
from app.config import *


size = [650, 450]
spn = 0.002

URL = f"https://static-maps.yandex.ru/v1?apikey={STATIC_APIKEY}"
URL += f"&size={size[0]},{size[1]}&spn={spn},{spn}"


def get_pics(addresses):
    for name, address in addresses.items():
        get_pic(name, address)


def get_pic(name, address, point=True):
    if exists(f"{IMAGES_DIR}/{name}.png"): return
    url = f"{URL}&ll={','.join(address[::-1])}"
    if point: url += f"&pt={','.join(address[::-1])},comma"
    response = get(url)
    if response.status_code == 200:
        with open(f"{IMAGES_DIR}/{name}.png", "wb") as file:
            file.write(response.content)
    else: raise Exception(f"[{response.status_code}] {response.text}")
