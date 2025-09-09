# Zendesk Articles Search

A Python implementation for searching Zendesk articles using the Zendesk API Search Articles [endpoint](https://developer.zendesk.com/api-reference/help_center/help-center-api/search/) 

## Overview

This project calls the Zendesk API endpoint using the search query and parameters and retrieves the list of articles for further processing.


## Configuration

Add your Zendesk API credentials either as environment variables or in a `.env` file:

```bash
ZENDESK_USER_EMAIL=your_user_email
ZENDESK_API_TOKEN=your_api_token
```

## Usage

The main script can be used as follows:

```python
import search

search.get_articles(
    query='your-query-string',
    per_page = 25,
    page = 1
)

```


## Search Outputs

The search outputs the following dictionary structure. 
Article objects and their format is documented [here](https://developer.zendesk.com/api-reference/help_center/help-center-api/articles/)

```json
    {
        "results": [
            "<Article 1>",
            "<Article 2>",
                ...
        ],
        "count",
        "page",
        "page_count",
        "per_page"
    }
```
