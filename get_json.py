import requests
import json
from bs4 import BeautifulSoup as bs


def get_landscape_json(landscape_url):
    try:
        html_content = requests.get(landscape_url).content
        soup = bs(html_content, 'html.parser')

        script_tag = soup.find('script')
        if script_tag:
            description_content = script_tag.find_next()
            if description_content and description_content.contents:
                description_obj = str(description_content.contents[0])
                return description_obj[23:586605]

        print('Expected JSON content not found.')
        return None

    except Exception as e:
        print(f'Get Request Failed: {e}')
        return None


def get_full_json(full_json_url):
    return json.dumps(requests.get(full_json_url).json())


def write_json(landscape_url, full_json_path):
    print('Fetching JSON')
    try:
        landscape_data = get_landscape_json(landscape_url)
        if landscape_data:
            with open('main.json', 'w') as file:
                file.write(landscape_data)
            print('Fetch Successful')
        else:
            print('Fetch Unsuccessful: No data returned')

        full_data = get_full_json(landscape_url + full_json_path)
        if full_data:
            with open('full.json', 'w') as full_file:
                full_file.write(full_data)

    except Exception as e:
        print(f'Fetch Unsuccessful: {e}')


if __name__ == '__main__':
    write_json('https://landscape.cncf.io', '/data/full.json')
