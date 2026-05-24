import requests
import os
import json
from requests.auth import HTTPBasicAuth

class QualysClient:
    def __init__(self, base_url=None, username=None, password=None, api_key=None):
        from tags_manager.models import QualysSettings
        db_settings = QualysSettings.objects.first()

        self.base_url = base_url or (db_settings.base_url if db_settings else os.getenv('QUALYS_BASE_URL'))
        self.username = username or (db_settings.username if db_settings else os.getenv('QUALYS_USERNAME'))
        self.password = password or (db_settings.password if db_settings else os.getenv('QUALYS_PASSWORD'))
        self.api_key = api_key or (db_settings.api_key if db_settings else os.getenv('QUALYS_API_KEY'))
        
        self.session = requests.Session()
        self.session.headers.update({
            'X-Requested-With': 'Antigravity Qualys Portal',
            'Accept': 'application/json',
        })
        
        if self.api_key:
            self.session.headers.update({'X-API-Key': self.api_key})
        elif self.username and self.password:
            self.session.auth = HTTPBasicAuth(self.username, self.password)

    def request(self, method, endpoint, **kwargs):
        from tags_manager.models import ApiRequest  # Local import to avoid circular dependencies
        
        url = f"{self.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        
        # Prepare payload string for logging
        payload = None
        if 'json' in kwargs:
            payload = json.dumps(kwargs['json'])
        elif 'data' in kwargs:
            payload = str(kwargs['data'])

        response_json = None
        status_code = 0
        response_text = ""

        try:
            response = self.session.request(method, url, **kwargs)
            status_code = response.status_code
            response_text = response.text
            response.raise_for_status()
            response_json = response.json()
            return response_json
        except Exception as e:
            if not status_code:
                status_code = 500
            response_text = str(e)
            raise e
        finally:
            # Log the request to the database
            try:
                ApiRequest.objects.create(
                    method=method,
                    endpoint=endpoint,
                    payload=payload,
                    status_code=status_code,
                    response_body=response_text[:10000] # Cap size
                )
            except Exception as log_error:
                print(f"Failed to log API request: {log_error}")

    def get(self, endpoint, **kwargs):
        return self.request('GET', endpoint, **kwargs)

    def post(self, endpoint, **kwargs):
        return self.request('POST', endpoint, **kwargs)
