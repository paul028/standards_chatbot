import sys
sys.path.extend(['.'])

import search
from loguru import logger
from pprint import pprint

if __name__ == '__main__':

	"""
	Sample script to get articles using a list of search query parameters.

	* query: The search text to be matched or a search string (default: '')
	* subdomain: Zendesk subdomain (default:https://support.Engineeringstandard.com)
	* locale: Limit the search to these locales (default:en-us)
	* section: Limit the search to articles in these sections (default: [])
	* category: Limit the search to articles in these categories (default: [])
	* per_page: A numeric value that indicates the maximum number of items that can be included in a response. 
				Returns a maximum of 100 articles per page. (default: 25)
	* page: page number (default: 1)
	* label_names: Search for articles with specific labels
	"""

	# query parameters
	queries = [
		"Adding Courses",
		"Viewing Reports",
		"Editing User Profiles",
		"Setting Up Enrollments",
		"Creating Curricula",
		"Tracking Progress",
		"Managing Certificates",
		"Configuring Course Settings",
		"Accessing History Logs",
		"Using Administrator Dashboards"
	]

	import pandas

	results = []
	for q in queries:
		logger.info(f'Querying - {q}')
		articles = search.get_articles(q, per_page=5)

		for article in articles:
			results.append(q, article['title'], article['html_url'])

	pandas.DataFrame(results)
		