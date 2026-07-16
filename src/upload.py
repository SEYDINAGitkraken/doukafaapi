import os

from werkzeug.utils import secure_filename

from src import app

UPLOAD_FOLDER = './uploads/'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


class InvalidUpload(ValueError):
    pass


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def upload_file(file, folder):
    if file is None or not hasattr(file, 'filename'):
        raise InvalidUpload('No file was provided')
    if not file.filename:
        raise InvalidUpload('The uploaded file must have a filename')
    if not allowed_file(file.filename):
        raise InvalidUpload('The uploaded file type is not allowed')

    filename = secure_filename(file.filename)
    if not filename:
        raise InvalidUpload('The uploaded filename is invalid')

    upload_folder = os.path.join(app.config['UPLOAD_FOLDER'], folder)
    os.makedirs(upload_folder, exist_ok=True)
    file.save(os.path.join(upload_folder, filename))
    return os.path.join(folder, filename).replace(os.sep, '/')
