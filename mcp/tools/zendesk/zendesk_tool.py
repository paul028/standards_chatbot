from dotenv import load_dotenv
import json
from loguru import logger
import os
import requests
from requests.auth import HTTPBasicAuth

def get_articles(
		query	  = '',
		subdomain = 'https://support.Engineeringstandard.com',
		locale    = 'en-us',
		section   = [],
		category  = [],
		label_names = [],
		per_page  = 25,
		page 	  = 1,
	):
	"""
	Uses the Zendesk API Search Articles endpoint to search for knowledge base articles. If the query parameter is used, 
	results are sorted by relevance according to the rules described in About Help Center End User Search in Zendesk help.
	Reference: https://support.zendesk.com/hc/en-us/articles/4408894061338-About-help-center-end-user-search

	Environment variables: ZENDESK_USER_EMAIL and ZENDESK_API_TOKEN should be set

	Args:
		* query: The search text to be matched or a search string (default: '')
		* subdomain: Zendesk subdomain (default:https://support.Engineeringstandard.com)
		* locale: Limit the search to these locales (default:en-us)
		* section: Limit the search to articles in these sections (default: [])
		* category: Limit the search to articles in these categories (default: [])
		* per_page: A numeric value that indicates the maximum number of items that can be included in a response. 
					Returns a maximum of 100 articles per page. (default: 25)
		* page: page number (default: 1)
		* label_names: Search for articles with specific labels

	Returns:
		* Dictionary with the following fields. Articles returned are of the same structure with the ouptut of the articles ingestion pipelines.
			{
				'results': [
					<Article 1>,
					<Article 2>,
					    ...
				],
				'count',
				'page',
				'page_count',
				'per_page'
			}
	"""

	# setup environment variables - reads the .env file and loads as OS environment variables
	load_dotenv()

	headers = {
		"Content-Type": "application/json",
	}

	email = os.environ.get('ZENDESK_USER_EMAIL')
	api_token = os.environ.get('ZENDESK_API_TOKEN')
 
	assert email is not None, "Email credential not provided. Include as environment variable: ZENDESK_USER_EMAIL"
	assert api_token is not None, "API token credential not provided. Include as environment variable: ZENDESK_API_TOKEN"

	# Use basic authentication
	auth = HTTPBasicAuth(f'{email}/token', api_token)

	url = f"{subdomain}/api/v2/help_center/articles/search?query={query}&locale={locale}"

	url = url + f"&category={','.join([str(id) for id in category])}"\
		if len(category) > 0 else url
	
	url = url + f"&section={','.join([str(id) for id in section])}"\
		if len(section) > 0 else url

	url = url + f"&label_names={','.join([str(label) for label in label_names])}"\
		if len(label_names) > 0 else url
	
	url = url + f"&page={page}"\
		if page else url
	
	url = url + f"&per_page={per_page}"\
		if per_page else url

	logger.info(url)

	try:
		response = requests.request(
			"GET",
			url,
			auth=auth,
			headers=headers)

		return json.loads(response.text)

	except Exception as e:
		logger.error(f'status code: {response.status_code}')
		logger.error(f'reason: {response.reason}')
		logger.error(f'headers: {response.headers}')

if __name__ == '__main__':
	articles = get_articles(query='voiceovers and badges', per_page=5)
	logger.debug(articles)
