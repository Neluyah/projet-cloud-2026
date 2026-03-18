import os
import json
import yaml
import logging
import time
from azure.storage.blob import BlobServiceClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Storage:
    def __init__(self):
        self.connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
        self.container_name = os.getenv("AZURE_CONTAINER_NAME", "data")
        self.local_data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        self.cache = {}
        self.ttl = int(os.getenv("CACHE_TTL", 60))

    def _get_data(self, filename):
        """Helper to get data from Azure or local file."""
        now = time.time()
        if filename in self.cache:
            cache_time, data = self.cache[filename]
            if now - cache_time < self.ttl:
                logger.info(f"Fetching {filename} from memory cache")
                return data

        content = None
        if self.connection_string:
            try:
                logger.info(f"Fetching {filename} from Azure Blob Storage")
                blob_service_client = BlobServiceClient.from_connection_string(self.connection_string)
                blob_client = blob_service_client.get_blob_client(container=self.container_name, blob=filename)
                download_stream = blob_client.download_blob()
                content = download_stream.readall()
            except Exception as e:
                logger.error(f"Error fetching from Azure: {e}")
        else:
            try:
                logger.info(f"Fetching {filename} from local storage")
                file_path = os.path.join(self.local_data_path, filename)
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
            except FileNotFoundError:
                logger.error(f"File {filename} not found locally at {file_path}")
        
        if content is not None:
            self.cache[filename] = (now, content)

        return content

    def get_events(self):
        content = self._get_data("events.json")
        if content:
            return json.loads(content)
        return []

    def get_news(self):
        content = self._get_data("news.json")
        if content:
            return json.loads(content)
        return []

    def get_faq(self):
        content = self._get_data("faq.yaml")
        if content:
            return yaml.safe_load(content)
        return []

    def is_ready(self):
        if self.connection_string:
            try:
                # Lightweight check to ensure Azure connection is responsive
                blob_service_client = BlobServiceClient.from_connection_string(self.connection_string)
                blob_service_client.get_account_information()
                return True
            except Exception as e:
                logger.error(f"Storage readiness check failed: {e}")
                return False
        return True

