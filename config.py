"""Configuration settings for the Markdown Notes Organizer."""
import os

class Config:
    """Application configuration."""

    # Base directory
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))

    # Notes storage directory
    NOTES_DIR = os.path.join(BASE_DIR, 'notes')

    # Database
    DATABASE_PATH = os.path.join(BASE_DIR, 'notes.db')

    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'
    HOST = os.environ.get('HOST', '127.0.0.1')
    PORT = int(os.environ.get('PORT', 5000))

    # Application settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'.md', '.markdown'}

    # Search settings
    SEARCH_RESULTS_LIMIT = 50

    @staticmethod
    def init_app(app):
        """Initialize application with configuration."""
        # Create notes directory if it doesn't exist
        os.makedirs(Config.NOTES_DIR, exist_ok=True)
