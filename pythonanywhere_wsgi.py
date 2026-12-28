# העתיקו את התוכן הזה לקובץ ה-WSGI באתר PythonAnywhere (לשונית Web → WSGI configuration file).
# החליפו USERNAME בשם המשתמש שלכם ב-PythonAnywhere.
import sys

path = "/home/USERNAME/kod-tzair-kod"
if path not in sys.path:
    sys.path.insert(0, path)

from app import app as application  # noqa: E402,F401
