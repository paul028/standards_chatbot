import os
import requests

from ingestion.utils.lib.app_logger import logger as app_logger

from ingestion.core.config_manager import ConfigManager


def retrieve_zendesk_articles():
    """
    Retrieves articles from the Zendesk Help Center API and saves their HTML content locally.

    This function performs the following steps:
    1. Fetches necessary configuration details (tokens, subdomain, email, language, save path)
       from the 'config.yaml' file via `ConfigManager`.
    2. Creates the local directory to save HTML files if it doesn't already exist.
    3. Iteratively calls the Zendesk Help Center API to fetch articles, handling pagination.
    4. For each article with a body, it constructs an HTML file (with the article title as an H1 tag,
       and the HTML URL and creation timestamp as meta tags for traceability)
       and saves it in the specified local directory.

    Authentication uses API token (email/token, API_TOKEN) as per Zendesk's requirements.

    Args:
        None (all parameters are retrieved from config.yaml).

    Returns:
        None (articles are saved as files; function exits if API retrieval fails).

    Raises:
        ValueError: If essential Zendesk configuration details are missing.
        OSError: If there's an issue creating the local save directory.
        requests.exceptions.RequestException: For any errors during the API request (HTTP, connection, timeout, etc.).
        Exception: Catches other potential unexpected errors during file operations or data processing.
    """
    app_logger.info("Starting retrieval of Zendesk articles.")

    # Initialize ConfigManager and get all necessary Zendesk credentials and paths
    config_manager = ConfigManager()
    ZENDESK_API_TOKEN = config_manager.get("zendesk_api_token")
    ZENDESK_USER_EMAIL = config_manager.get("zendesk_user_email")
    ZENDESK_SUBDOMAIN = config_manager.get("zendesk_subdomain")
    language = config_manager.get("language")
    save_path = config_manager.get("zendesk_htmls_path")

    # Validate essential configurations
    if not all([ZENDESK_API_TOKEN, ZENDESK_USER_EMAIL, ZENDESK_SUBDOMAIN, language, save_path]):
        app_logger.critical(
            "Missing one or more Zendesk configuration details (token, email, subdomain, language, or save path). "
            "Please check config.yaml."
        )
        raise ValueError("Missing Zendesk configuration details.")

    # Prepare credentials for API request
    credentials = (f"{ZENDESK_USER_EMAIL}/token", ZENDESK_API_TOKEN)
    
    # Ensure the directory where articles will be saved exists
    if not os.path.exists(save_path):
        app_logger.info(f"Creating save directory for Zendesk articles: {save_path}")
        try:
            os.makedirs(save_path)
        except OSError as e:
            app_logger.critical(f"Failed to create directory '{save_path}': {e}. Exiting.", exc_info=True)
            raise # Re-raise the exception to stop execution

    # Construct the initial API endpoint for articles
    endpoint = f"{ZENDESK_SUBDOMAIN}/api/v2/help_center/{language.lower()}/articles.json"
    app_logger.info(f"Initial Zendesk API endpoint: {endpoint}")

    article_count = 0
    articles_with_html_url_count = 0 # New counter for articles with html_url

    # Loop to handle pagination and retrieve all articles
    while endpoint:
        app_logger.debug(f"Fetching articles from: {endpoint}")
        try:
            response = requests.get(endpoint, auth=credentials, timeout=30)
            response.raise_for_status() # Raises HTTPError for bad responses (4xx or 5xx)
            data = response.json()

            for article in data["articles"]:
                # Skip articles that have no body content
                if article["body"] is None:
                    app_logger.warning(f"Skipping article {article['id']} ('{article['title']}') as it has no body.")
                    continue

                # Prepare the HTML content for saving, including the html_url and created_at
                title_html = f"<h1>{article['title']}</h1>"
                
                html_url_meta = ""
                if "html_url" in article and article["html_url"]:
                    html_url_meta = f'<meta name="original-url" content="{article["html_url"]}">\n'
                    articles_with_html_url_count += 1 # Increment count if html_url exists

                created_at_meta = ""
                if "created_at" in article and article["created_at"]:
                    created_at_meta = f'<meta name="created-at" content="{article["created_at"]}">\n'
                
                filename = f'{article["id"]}.html'
                file_path = os.path.join(save_path, filename)

                # Combine title, meta tags, and body
                full_html_content = (
                    f"<!DOCTYPE html>\n<html>\n<head>\n<meta charset=\"utf-8\">\n"
                    f"{html_url_meta}"
                    f"{created_at_meta}"
                    f"<title>{article['title']}</title>\n</head>\n<body>\n"
                    f"{title_html}\n{article['body']}\n</body>\n</html>"
                )

                # Write the article title, html_url, created_at, and body to an HTML file
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(full_html_content)
                
                app_logger.info(f"Saved article {article['id']} ('{article['title']}') to {filename}. "
                                f"URL: {article.get('html_url', 'N/A')}, Created: {article.get('created_at', 'N/A')}")
                article_count += 1
            
            # Check for the next page URL to continue pagination
            endpoint = data.get("next_page", None)
            if endpoint:
                app_logger.debug(f"Next page found: {endpoint}")
            else:
                app_logger.info("No more pages of articles found.")

        except requests.exceptions.HTTPError as e:
            app_logger.error(
                f"HTTP error retrieving articles from {endpoint}: {e} (Status Code: {e.response.status_code}). "
                "Re-raising to stop execution.", exc_info=True
            )
            raise
        except requests.exceptions.ConnectionError as e:
            app_logger.error(
                f"Connection error while trying to reach Zendesk API: {e}. "
                "Please check your internet connection or API endpoint. Re-raising to stop execution.", exc_info=True
            )
            raise
        except requests.exceptions.Timeout as e:
            app_logger.error(
                f"Request to Zendesk API timed out: {e}. Re-raising to stop execution.", exc_info=True
            )
            raise
        except requests.exceptions.RequestException as e:
            app_logger.error(
                f"An unexpected request error occurred: {e}. Re-raising to stop execution.", exc_info=True
            )
            raise
        except Exception as e:
            app_logger.error(
                f"An unexpected error occurred during Zendesk article processing: {e}. "
                "Re-raising to stop execution.", exc_info=True
            )
            raise

    app_logger.info(f"Finished retrieving a total of {article_count} Zendesk articles.")
    app_logger.info(f"Of these, {articles_with_html_url_count} articles included an 'html_url'.")