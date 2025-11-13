import json


def read_jsons():
    try:
        with open('./full.json', 'r') as full:
            full_json = json.load(full)
    except Exception as e:
        print(f"❌ ERROR: Failed to load full.json - {e}")
        raise

    try:
        with open('./main.json', 'r') as main:
            main_json = json.load(main)
    except Exception as e:
        print(f"❌ ERROR: Failed to load main.json - {e}")
        raise

    return [full_json, main_json]


def create_ultimate_json():
    """Create the ultimate JSON with filtered and enriched data"""
    ultimate_data = []
    [full_json, main_json] = read_jsons()

    # Create a mapping from item id to main.json data for maturity lookup
    main_items_by_id = {item['id']: item for item in main_json['items']}

    # Process each item from full.json
    failed_github_lookups = 0
    missing_maturity_items = 0
    
    for item in full_json['items']:
        item_id = item['id']

        # Get maturity from main.json
        main_item = main_items_by_id.get(item_id, {})
        maturity = main_item.get('maturity', 'no_maturity')
        
        # Log missing maturity data
        if not main_item:
            missing_maturity_items += 1
            if missing_maturity_items <= 3:  # Only show first 3
                print(f"⚠️  WARNING: Item '{item['name']}' (id: {item_id}) not found in main.json")

        # Filter: Only sandbox and incubating
        if maturity not in ['sandbox', 'incubating']:
            continue

        # Collect GitHub data for this item's repositories
        github_stats = []
        total_stars = 0
        primary_repo_stats = None
        missing_repos = []

        repositories = item.get('repositories', [])
        
        # Check for items without repositories
        if not repositories:
            print(f"⚠️  WARNING: '{item['name']}' has no repositories")
        
        for repo in repositories:
            repo_url = repo.get('url', '')
            if repo_url in full_json['github_data']:
                try:
                    gh_data = full_json['github_data'][repo_url]
                    stars = gh_data.get('stars', 0)
                    total_stars += stars

                    repo_stats = {
                        'url': repo_url,
                        'stars': stars,
                        'primary': repo.get('primary', False),
                        'latest_commit': gh_data.get('latest_commit', ''),
                        'contributors': gh_data.get('contributors', 0),
                        'languages': gh_data.get('languages', {}),
                        'license': gh_data.get('license', ''),
                        'description': gh_data.get('description', ''),
                        'topics': gh_data.get('topics', []),
                    }
                    github_stats.append(repo_stats)

                    if repo.get('primary', False):
                        primary_repo_stats = repo_stats
                except Exception as e:
                    print(f"❌ ERROR: Failed to process GitHub data for {repo_url} - {e}")
            else:
                missing_repos.append(repo_url)
                failed_github_lookups += 1

        # Log missing GitHub data
        if missing_repos:
            print(f"⚠️  WARNING: '{item['name']}' missing GitHub data for {len(missing_repos)} repos: {missing_repos[:2]}{'...' if len(missing_repos) > 2 else ''}")

        # Create the ultimate item
        ultimate_item = {
            'id': item_id,
            'name': item['name'],
            'maturity': maturity,
            'category': item.get('category', ''),
            'subcategory': item.get('subcategory', ''),
            'description': item.get('description', ''),
            'homepage_url': item.get('homepage_url', ''),
            'website': item.get('website', ''),
            'twitter_url': item.get('twitter_url', ''),
            'logo': item.get('logo', ''),
            'oss': item.get('oss', False),
            'total_stars': total_stars,
            'repository_count': len(repositories),
            'primary_repository': primary_repo_stats,
            'all_repositories': github_stats,
        }

        ultimate_data.append(ultimate_item)

    # Sort by total stars descending
    ultimate_data.sort(key=lambda x: x['total_stars'], reverse=True)

    # Summary of issues
    if failed_github_lookups > 0:
        print(f"⚠️  SUMMARY: {failed_github_lookups} repository URLs missing GitHub data")
    if missing_maturity_items > 3:
        print(f"⚠️  SUMMARY: {missing_maturity_items} items missing maturity data (showed first 3)")

    # Save to file
    try:
        with open('./ultimate.json', 'w') as f:
            json.dump(ultimate_data, f, indent=2)
    except Exception as e:
        print(f"❌ ERROR: Failed to save ultimate.json - {e}")
        raise

    return ultimate_data

if __name__ == '__main__':
    create_ultimate_json()
