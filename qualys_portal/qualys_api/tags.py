from .client import QualysClient

class QualysTags:
    def __init__(self, client=None):
        self.client = client or QualysClient()

    def list_tags(self):
        """Fetch all tags using the Asset Management API v2 search."""
        return self.search_tags()

    def search_tags(self, filters=None):
        """
        Search/List tags using filters.
        Endpoint: /qps/rest/2.0/search/am/tag
        """
        endpoint = "/qps/rest/2.0/search/am/tag"
        payload = {
            "ServiceRequest": {
                "filters": filters or {
                    "Criteria": [{"field": "name", "operator": "CONTAINS", "value": ""}]
                }
            }
        }
        return self.client.post(endpoint, json=payload)

    def create_tag(self, data):
        """
        Create a new tag.
        Endpoint: /qps/rest/2.0/create/am/tag
        """
        endpoint = "/qps/rest/2.0/create/am/tag"
        payload = {
            "ServiceRequest": {
                "data": {
                    "Tag": data
                }
            }
        }
        return self.client.post(endpoint, json=payload)

    def update_tag(self, tag_id, data):
        """
        Update an existing tag.
        Endpoint: /qps/rest/2.0/update/am/tag/<id>
        """
        endpoint = f"/qps/rest/2.0/update/am/tag/{tag_id}"
        payload = {
            "ServiceRequest": {
                "data": {
                    "Tag": data
                }
            }
        }
        return self.client.post(endpoint, json=payload)

    def delete_tag(self, tag_id):
        """
        Delete a tag.
        Endpoint: /qps/rest/2.0/delete/am/tag/<id>
        """
        endpoint = f"/qps/rest/2.0/delete/am/tag/{tag_id}"
        payload = {"ServiceRequest": {}}
        return self.client.post(endpoint, json=payload)

    def get_tag_count(self):
        """Fetch the count of tags."""
        endpoint = "/qps/rest/2.0/count/am/tag"
        return self.client.get(endpoint)
