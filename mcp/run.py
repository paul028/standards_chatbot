import argparse
import os

from dotenv import load_dotenv
from loguru import logger
from mcp.server.fastmcp import FastMCP
from pprint import pprint
from tools.zendesk import zendesk_tool
from tools.opensearch import opensearch_tool
from tools.opensearch.utils import auth
from starlette.requests import Request
from starlette.responses import PlainTextResponse


# Load dotenv file
load_dotenv()

# Get parameter values from arguments
parser = argparse.ArgumentParser()
parser.add_argument("-p", "--port", help = "MCP Port number (default: 8001)", default = 8001)
parser.add_argument("-n", "--num_pages", help = "Default number of articles returned (default: 3)", default = 3)
parser.add_argument("-w", "--workers", help = "Default number of workers (default: 3)", default = 3)
parser.add_argument("-host", "--host", help = "MCP Host", default = "0.0.0.0")
args = parser.parse_args()

mcp = FastMCP("ZendeskSearch", port=args.port, host=args.host, workers=int(args.workers))

# Initialize AWS ES Auth for API authentication
aws_auth = auth.Auth(service='es')

# initialize opensearch client 
opensearch_client = opensearch_tool.OpenSearchTool(
        host=os.environ.get("OPENSEARCH_HOST", "localhost"), 
        port=os.environ.get("OPENSEARCH_PORT", 9200))

@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> PlainTextResponse:
    """Basic health check that the server is running."""
    return PlainTextResponse("OK")

@mcp.tool(name='zendesk_search', description="Calls the Zendesk Search API and returns article contents, titles, and URL based on the provided user query")
def zendesk_search(query: str, per_page: int = int(args.num_pages)) -> str:
    """Calls the Zendesk Search API and returns article contents, titles, and URL based on the provided user query"""
    logger.info(f'Searching articles using query: {query}')
    articles = zendesk_tool.get_articles(query, per_page=per_page, page=1)['results']

    if len(articles) > 0:
        logger.debug(list(map(lambda article: {'title': article['title'], 'url': article['html_url']}, articles)))
        return str([
                    {
                        'title': article['title'],
                        'text':article['body'], 
                        'reference':article['html_url']
                    }   for article in articles[0:per_page]
                ])
    else:
        return "No articles found for the provided query"

@mcp.tool(name="doc_semantic_search", description="run semantic search on query using embeddings. Accepts a collection parameter")
def doc_semantic_search(query: str, index: str = 'zendesk-articles', size: int = 5):
    articles =  opensearch_client.semantic_search(query = query, index = index, size = size, auth=aws_auth.get_aws_auth())
    logger.debug(list(map(lambda article: {'title': article['title'], 'url': article['html_url']}, articles)))
    return articles

if __name__ == "__main__": 
    mcp.settings.stateless_http = True
    mcp.run(transport="streamable-http")
