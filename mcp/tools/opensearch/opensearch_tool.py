"""

MCP (Model Context Protocol) tool that uses OpenSearch to perform semantic matching on a user query against the indices of ingested documents.

Requirements:
* OPENAI_API_KEY stored in environment variable (for embedding the user query for semantic matching)
* Running OpenSearch cluster - either locally or as an AWS cluster
* Initialized OpenSearch index with ingested documents with a `vector` field type for semantic searching

"""
import requests
import os
from loguru import logger
from openai import OpenAI
from requests_aws4auth import AWS4Auth
from typing import Union, Tuple, List, Dict

class OpenSearchTool:

	DEFAULT_OPENAI_EMBEDDING_MODEL 	= "text-embedding-3-large"
	DEFAULT_OPENSEARCH_INDEX 		= "zendesk-articles"
	DEFAULT_OPENSEARCH_VECTOR_FIELD = "vector_field"

	def __init__(self, host: str, port: int = 9200, embedding_model: str = DEFAULT_OPENAI_EMBEDDING_MODEL, verify: bool = True):
	
		"""
		Initialize OpenSearchTool and OpenAI client

		Parameters
		- host: OpenSearch host without the preceding "https://"
		- port: OpenSearch port. 
		  * Default port for localhost clusters (9200)
		  * For AWS cluster, use port 443 (HTTPS)
		- embedding_model: OpenAI embedding model used to embed the user query. Default: text-embedding-3-large
		  * embedding_model should be the same as the embedding model used in ingesting documents. Also make sure both are of the same dimension size.
		- verify: Check whether to verify certificate of OpenSearch host.
		"""
		self.host = host
		self.port = port
		self.openai_client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
		self.embedding_model = embedding_model
		self.verify = verify
	
	def __json_headers(self) -> Dict:
		"""
		Returns content-type header for application/json content type
		"""
		return {
		  'Content-Type': 'application/json',
		}
	
	def __format_output(self, article: Dict) -> Dict:
		"""
		Format input article into the desired structure for MCP output
		"""
		return {
			"text": 	article["text"],
			"title": 	article["metadata"]["title"],
			"html_url": article["metadata"]["html_url"],
			"date": 	article["metadata"]["datetime"]
		}
	
	def embed_text(self, text: str) -> List:
		"""
		Calls the OpenAI embedding model to create embedding from input text
		"""
		response = self.openai_client.embeddings.create(model=self.embedding_model, input=text)
		return response.data[0].embedding
	
	def list_indices(self, auth: Union[AWS4Auth,Tuple]) -> Dict:
		"""
		Calls the indices API to list available OpenSearch indices and their status
		"""
		logger.info(f'running list indices')
		url = f"https://{self.host}:{self.port}/_cat/indices?format=json"
		logger.info(f'{url}')
		response = requests.request("GET", url, verify=self.verify, auth=auth)
		return response.json()
	
	def describe_index(self, index: str, auth: Union[AWS4Auth,Tuple]) -> Dict:
		"""
		Describes a provided index - outputs a dict contatining index mappings and settings
		"""
		
		# index mappings
		url = f'https://{self.host}:{self.port}/{index}/_mapping?pretty'
		response = requests.request("GET", url, verify=True, auth=auth)
		mappings = response.json()

		# index settings
		url = f'https://{self.host}:{self.port}/{index}/_settings?pretty'
		response = requests.request("GET", url, verify=True, auth=auth)
		settings = response.json()
		
		return {
			"index": index,
			"mappings": mappings,
			"settings": settings
		}
	
	def semantic_search(self, query: str, auth: Union[AWS4Auth,Tuple], index: str = DEFAULT_OPENSEARCH_INDEX, size: int=5, vector_field: str = DEFAULT_OPENSEARCH_VECTOR_FIELD) -> List:
		"""
		Calls the Search API to run semantic search

		Parameters
		- query: 	user query
		- auth: 	auth used can be a tuple of (username, password) or AWS4Auth object
		- index:	OpenSearch index (default: zendesk-articles)
		- size: 	number of documents to be retrieved
		- vector_field: embedding vector field in the index where the query will be semantically searched against (field must be knn_vector type)

		Returns
		- list of matched documents
		"""
		logger.info(f'running semantic search (query={query}, index={index}, size={size})')
		url = f"https://{self.host}:{self.port}/{index}/_search"
		logger.info(url)
		payload = {
		  "size": size,
		  "query": {
		    "knn": {
		      vector_field: {
		        "vector": self.embed_text(query),
		        "k": size
		      }
		    }
		  }
		}
		response = requests.post(url, headers=self.__json_headers(), json=payload, verify=self.verify, auth=auth)
		response = response.json()
		if 'hits' in response:
			return [self.__format_output(r['_source']) for r in response['hits']['hits']]
		else:
			return response
