from unittest.mock import Mock, patch

from django.core.exceptions import ImproperlyConfigured
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase

from .supabase_storage import SupabasePrivateStorage


class SupabaseStorageTests(SimpleTestCase):
    def setUp(self):
        self.storage = SupabasePrivateStorage('https://example.supabase.co',
                                              'sb_secret_test', 'servinn-private')

    @patch('accounts.supabase_storage.requests.request')
    def test_upload_is_private_and_does_not_overwrite(self, request):
        request.return_value = Mock(status_code=200)
        self.storage.save('abc123', SimpleUploadedFile('id.pdf', b'%PDF-test'))
        args, kwargs = request.call_args
        self.assertEqual(args[0], 'POST')
        self.assertEqual(kwargs['headers']['apikey'], 'sb_secret_test')
        self.assertNotIn('Authorization', kwargs['headers'])
        self.assertEqual(kwargs['headers']['x-upsert'], 'false')
        self.assertFalse(kwargs['allow_redirects'])

    @patch('accounts.supabase_storage.requests.request')
    def test_download_and_missing_document(self, request):
        response = Mock(status_code=200)
        response.iter_content.return_value = [b'%PDF-test']
        request.return_value = response
        with self.storage.open('abc123') as document:
            self.assertEqual(document.read(), b'%PDF-test')
        response.close.assert_called_once()
        request.return_value = Mock(status_code=404)
        with self.assertRaises(FileNotFoundError):
            self.storage.open('abc123')

    @patch('accounts.supabase_storage.requests.request')
    def test_legacy_missing_object_is_not_a_service_outage(self, request):
        request.return_value = Mock(status_code=400)
        request.return_value.json.return_value = {'statusCode': '404', 'error': 'not_found'}
        with self.assertRaises(FileNotFoundError):
            self.storage.open('abc123')

    @patch('accounts.supabase_storage.requests.request')
    def test_denied_request_does_not_expose_provider_body(self, request):
        request.return_value = Mock(status_code=403, text='private provider details')
        with self.assertRaisesRegex(RuntimeError, 'Check the private bucket') as error:
            self.storage.open('abc123')
        self.assertNotIn('private provider details', str(error.exception))

    def test_rejects_external_hosts_paths_and_invalid_files(self):
        with self.assertRaises(ImproperlyConfigured):
            SupabasePrivateStorage('https://example.org', 'sb_secret_test', 'private')
        with self.assertRaises(ValueError):
            self.storage.open('../secret')
        with self.assertRaises(ValueError):
            self.storage.save('abc123', SimpleUploadedFile('bad.html', b'<html>'))
