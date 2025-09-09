from search import search
from loguru import logger
from pprint import pprint

if __name__ == '__main__':

	"""
	Sample script to get articles using a search query parameter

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

	query = 'add course details'
	articles = search.get_articles(query, per_page=5, page=1)
	pprint(articles)