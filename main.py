from get_json import write_json
from parse_json import create_ultimate_json

if __name__ == '__main__':
    write_json('https://landscape.cncf.io', '/data/full.json')
    create_ultimate_json()
