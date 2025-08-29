import requests
from bs4 import BeautifulSoup
import csv
import time
import os

URL = "https://www.olx.ua/uk/transport/legkovye-avtomobili/"
HOST = "https://www.olx.ua"

folder = r"C:\Users\kosty\OneDrive\Робочий стіл\parc"
os.makedirs(folder, exist_ok=True)
CSV = os.path.join(folder, "cars.csv")

HEADERS = {
    "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
}

def get_html(url, params=None):
    return requests.get(url, headers=HEADERS, params=params)

def get_content(html):
    soup = BeautifulSoup(html, "html.parser")
    items = soup.find_all('div', class_="css-1r93q13")
    cards = []
    for item in items:
        title_item = item.find_next('h4', class_="css-1g61gc2")
        title = title_item.get_text(strip=True) if title_item else "—"

        price_item = item.find_next('p', class_="css-uj7mm0")
        price = price_item.get_text(strip=True) if price_item else "—"

        link_item = item.find_next('a', class_="css-1tqlkj0")
        link = HOST + str(link_item.get('href')) if link_item else "—"

        cards.append({
            "Title": title,
            "Price": price,
            "Link": link
        })
    return cards

def get_car_details(link):
    html = get_html(link)
    if html.status_code != 200:
        return {"Transmission": "—", "Mileage": "—", "Fuel": "—", "Photo": "—"}
    
    soup = BeautifulSoup(html.text, "html.parser")
    details = {"Transmission": "—", "Mileage": "—", "Fuel": "—", "Photo": "—"}

    # характеристики авто
    char_blocks = soup.find_all("p", class_="css-xl6fe0-Text")
    for block in char_blocks:
        text = block.get_text(strip=True)
        if "Коробка передач" in text or "Трансмісія" in text:
            details["Transmission"] = text
        elif "Пробіг" in text:
            details["Mileage"] = text
        elif "Вид пального" in text or "Тип палива" in text:
            details["Fuel"] = text

    # головне фото
    photo_tag = soup.find("img", class_="css-1bmvjcs")
    if photo_tag:
        details["Photo"] = photo_tag.get("src")

    return details

def save_to_csv(cards, path):
    with open(path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile, delimiter=";")
        writer.writerow(['Title', 'Price', 'Link', 'Transmission', 'Mileage', 'Fuel', 'Photo'])
        for card in cards:
            writer.writerow([
                card['Title'],
                card['Price'],
                card['Link'],
                card.get('Transmission', "—"),
                card.get('Mileage', "—"),
                card.get('Fuel', "—"),
                card.get('Photo', "—")
            ])
    print("✅ CSV збережено тут:", os.path.abspath(path))

def parser():
    pagination = int(input("Enter number of pages you want to parse: "))
    html = get_html(URL)
    if html.status_code == 200:
        cards = []
        for page in range(1, pagination + 1):
            print(f"Parsing page {page}")
            html = get_html(URL, params={'page': page})
            car_list = get_content(html.text)

            for car in car_list:
                print(f"  → Fetching details: {car['Title']}")
                details = get_car_details(car['Link'])
                car.update(details)
                time.sleep(1)  

            cards.extend(car_list)
            save_to_csv(cards, CSV)

        print("Done! Data saved.")
    else:
        print("Error:", html.status_code)

parser()
