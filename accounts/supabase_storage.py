"""Private, server-only document storage. Never expose the API key or object URL."""
from io import BytesIO
import re
from urllib.parse import quote

import requests
from django.core.files.base import File
from django.core.exceptions import ImproperlyConfigured


class SupabasePrivateStorage:
    limit = 5 * 1024 * 1024

    def __init__(self, url, key, bucket):
        self.url = url.rstrip('/')
        if not re.fullmatch(r'https://[a-z0-9-]+\.supabase\.co', self.url):
            raise ImproperlyConfigured('SUPABASE_URL must be your HTTPS project URL.')
        if not key.startswith('sb_secret_') or not re.fullmatch(r'[a-zA-Z0-9_-]+', bucket):
            raise ImproperlyConfigured('Configure SUPABASE_SECRET_KEY and SUPABASE_STORAGE_BUCKET.')
        self.key, self.bucket = key, bucket

    def _request(self, method, name, **kwargs):
        if not re.fullmatch(r'[a-zA-Z0-9_-]+', name):
            raise ValueError('Invalid private document reference.')
        headers = {'apikey': self.key, **kwargs.pop('headers', {})}
        url = f'{self.url}/storage/v1/object/{quote(self.bucket)}/{quote(name)}'
        if method == 'DELETE':
            url = f'{self.url}/storage/v1/object/{quote(self.bucket)}'
            kwargs['json'] = {'prefixes': [name]}
        try:
            response = requests.request(
                method, url,
                headers=headers, timeout=(10, 30), allow_redirects=False, **kwargs)
        except requests.RequestException:
            raise RuntimeError('Document storage is unavailable. Please try again.') from None
        # Older Storage responses wrap a missing object in HTTP 400.
        # Inspect only known codes; never expose provider messages or file paths.
        missing = response.status_code == 404
        if response.status_code == 400 and method == 'GET':
            try:
                details = response.json()
            except ValueError:
                details = {}
            if isinstance(details, dict):
                missing = (details.get('code') in ('NoSuchKey', 'NoSuchObject', 'not_found')
                           or str(details.get('statusCode')) == '404')
        if missing:
            response.close()
            raise FileNotFoundError('Document unavailable.')
        if not 200 <= response.status_code < 300:
            response.close()
            raise RuntimeError('Document storage request failed. Check the private bucket and server settings.')
        return response

    def save(self, name, content):
        data = content.read(self.limit + 1)
        if len(data) > self.limit:
            raise ValueError('Documents must be 5 MB or smaller.')
        if data.startswith(b'%PDF-'):
            mime = 'application/pdf'
        elif data.startswith(b'\x89PNG\r\n\x1a\n'):
            mime = 'image/png'
        elif data.startswith(b'\xff\xd8\xff'):
            mime = 'image/jpeg'
        else:
            raise ValueError('Upload a JPG, PNG or PDF document.')
        response = self._request('POST', name, data=data,
                                 headers={'Content-Type': mime, 'x-upsert': 'false'})
        response.close()
        return name

    def open(self, name, mode='rb'):
        if mode != 'rb':
            raise ValueError('Private documents are read-only.')
        response = self._request('GET', name, stream=True)
        try:
            output = BytesIO()
            for chunk in response.iter_content(65536):
                if output.tell() + len(chunk) > self.limit:
                    raise ValueError('Document exceeds the storage limit.')
                output.write(chunk)
            output.seek(0)
            return File(output, name=name)
        except requests.RequestException:
            raise RuntimeError('Document download failed. Please try again.') from None
        finally:
            response.close()

    def delete(self, name):
        try:
            self._request('DELETE', name).close()
        except FileNotFoundError:
            pass
