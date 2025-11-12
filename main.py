import requests
from bs4 import BeautifulSoup as bs


def categories(landscape_url):
    html_content = requests.get(landscape_url).content
    soup = bs(html_content, 'html.parser')
    print(soup.find_all("script"))


def main():
    print('Hello from landspace-scrape!')
    categories('https://landscape.cncf.io/')


if __name__ == '__main__':
    main()
