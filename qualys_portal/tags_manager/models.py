from django.db import models

class ApiRequest(models.Model):
    method = models.CharField(max_length=10)
    endpoint = models.CharField(max_length=255)
    payload = models.TextField(null=True, blank=True)
    status_code = models.IntegerField()
    response_body = models.TextField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'requests'
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.method} {self.endpoint} - {self.status_code}"

class QualysSettings(models.Model):
    base_url = models.URLField(max_length=255, default="https://qualysapi.qualys.com")
    username = models.CharField(max_length=100, blank=True, null=True)
    password = models.CharField(max_length=100, blank=True, null=True)
    api_key = models.CharField(max_length=255, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Qualys Settings"
        verbose_name_plural = "Qualys Settings"

    def __str__(self):
        return f"Qualys Settings ({self.base_url})"
