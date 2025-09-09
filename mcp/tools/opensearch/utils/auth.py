
"""
Helper file for creating session and getting credentials from the attached AWS IAM profile.
"""
import botocore.session

from loguru import logger
from requests_aws4auth import AWS4Auth

class Auth:

	def __init__ (self, service: str, region: str = 'us-east-1'):
		"""
		Initializes the Auth class with service and region parameters

		Params:
		- service: 	AWS service (e.g 's3', 'es', etc.) with the proper permissions granted to the IAM role.
		- region: 	AWS account region - default: 'us-east-1'
		"""
		self.service = service
		self.region = region


	def get_aws_auth(self) -> AWS4Auth:
		"""
		Utility function to manage AWS credentials from the attached IAM role. This handles the auto-refreshing of session tokens upon expiry.

		Returns
		- AWS4Auth object which can be passed as `auth` parameter in requests
		"""
		session = botocore.session.get_session()
		credentials = session.get_credentials()
		aws_auth = AWS4Auth(credentials.access_key, 
			credentials.secret_key, 
			self.region, 
			self.service,
			session_token=credentials.token)
		return aws_auth
