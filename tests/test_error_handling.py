import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from sqlalchemy.exc import SQLAlchemyError
from werkzeug.datastructures import FileStorage

from src import app, db
from src.flaskModels.usersModel import User
from src.upload import InvalidUpload, upload_file


@app.route('/test/unexpected-error')
def unexpected_error():
    raise RuntimeError('sensitive details')


@app.route('/test/database-error')
def database_error():
    raise SQLAlchemyError('sensitive database details')


class ErrorHandlerTests(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = False
        self.client = app.test_client()

    def test_http_errors_are_returned_as_json(self):
        response = self.client.get('/api/missing')

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json()['error'], 'Not Found')

    def test_unexpected_errors_are_logged_without_leaking_details(self):
        with patch.object(db.session, 'rollback') as rollback:
            with self.assertLogs(app.logger.name, level='ERROR') as logs:
                response = self.client.get('/test/unexpected-error')

        self.assertEqual(response.status_code, 500)
        rollback.assert_called_once_with()
        self.assertIn('Unhandled exception', logs.output[0])
        self.assertEqual(
            response.get_json(),
            {
                'error': 'Internal Server Error',
                'message': 'An unexpected error occurred',
            },
        )
        self.assertNotIn(b'sensitive details', response.data)

    def test_database_errors_use_a_safe_response(self):
        with patch.object(db.session, 'rollback') as rollback:
            with self.assertLogs(app.logger.name, level='ERROR') as logs:
                response = self.client.get('/test/database-error')

        self.assertEqual(response.status_code, 500)
        rollback.assert_called_once_with()
        self.assertIn('Database operation failed', logs.output[0])
        self.assertEqual(
            response.get_json(),
            {
                'error': 'Internal Server Error',
                'message': 'A database operation failed',
            },
        )
        self.assertNotIn(b'sensitive database details', response.data)


class UploadErrorHandlingTests(unittest.TestCase):
    def test_missing_file_is_rejected(self):
        with self.assertRaisesRegex(InvalidUpload, 'No file was provided'):
            upload_file(None, 'users')

    def test_disallowed_file_type_is_rejected(self):
        file = FileStorage(stream=BytesIO(b'data'), filename='avatar.exe')

        with self.assertRaisesRegex(InvalidUpload, 'not allowed'):
            upload_file(file, 'users')

    def test_valid_file_is_saved_and_returned(self):
        file = FileStorage(stream=BytesIO(b'image'), filename='avatar.png')

        with TemporaryDirectory() as directory:
            original_folder = app.config['UPLOAD_FOLDER']
            app.config['UPLOAD_FOLDER'] = directory
            try:
                stored_name = upload_file(file, 'users')
            finally:
                app.config['UPLOAD_FOLDER'] = original_folder

            self.assertEqual(stored_name, 'users/avatar.png')
            self.assertEqual(
                Path(directory, 'users', 'avatar.png').read_bytes(),
                b'image',
            )

    def test_unimplemented_follower_lookup_fails_explicitly(self):
        with self.assertRaisesRegex(NotImplementedError, 'not implemented'):
            User().get_followers()


if __name__ == '__main__':
    unittest.main()
