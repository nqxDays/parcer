import requests
from bs4 import BeautifulSoup

URL = "https://kinoukr.tv/top100.html"

films = []
allData = []

page = requests.get("URL")

soup = BeautifulSoup(page.text, 'html.parser')

data = soup('div', class_="rel-title")

with open("films.txt", "w+") as f:
    for film in data:
        f.write(film.txt)