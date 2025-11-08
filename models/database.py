"""Database management for notes indexing."""
import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager
from config import Config


class Database:
    """Handle all database operations."""

    def __init__(self, db_path=None):
        """Initialize database connection."""
        self.db_path = db_path or Config.DATABASE_PATH
        self.init_db()

    @contextmanager
    def get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_db(self):
        """Initialize database tables."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Notes table for indexing
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    path TEXT UNIQUE NOT NULL,
                    title TEXT NOT NULL,
                    content TEXT,
                    folder TEXT,
                    created_at TEXT NOT NULL,
                    modified_at TEXT NOT NULL
                )
            ''')

            # Tags table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tags (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL
                )
            ''')

            # Note-Tag junction table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS note_tags (
                    note_id INTEGER,
                    tag_id INTEGER,
                    FOREIGN KEY (note_id) REFERENCES notes (id) ON DELETE CASCADE,
                    FOREIGN KEY (tag_id) REFERENCES tags (id) ON DELETE CASCADE,
                    PRIMARY KEY (note_id, tag_id)
                )
            ''')

            # Backlinks table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS backlinks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_note_id INTEGER,
                    target_note_path TEXT,
                    link_text TEXT,
                    FOREIGN KEY (source_note_id) REFERENCES notes (id) ON DELETE CASCADE
                )
            ''')

            # Create indexes for better search performance
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_notes_path ON notes(path)
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_notes_title ON notes(title)
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_tags_name ON tags(name)
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_backlinks_target ON backlinks(target_note_path)
            ''')

            # Create full-text search virtual table
            cursor.execute('''
                CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(
                    path,
                    title,
                    content,
                    tokenize='porter'
                )
            ''')

    def index_note(self, path, title, content, folder, tags=None):
        """Index a note in the database."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            now = datetime.now().isoformat()

            # Insert or update note
            cursor.execute('''
                INSERT INTO notes (path, title, content, folder, created_at, modified_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(path) DO UPDATE SET
                    title = excluded.title,
                    content = excluded.content,
                    folder = excluded.folder,
                    modified_at = excluded.modified_at
            ''', (path, title, content, folder, now, now))

            note_id = cursor.lastrowid
            if note_id == 0:  # Update case
                cursor.execute('SELECT id FROM notes WHERE path = ?', (path,))
                note_id = cursor.fetchone()[0]

            # Update FTS index
            cursor.execute('''
                INSERT INTO notes_fts (rowid, path, title, content)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(rowid) DO UPDATE SET
                    path = excluded.path,
                    title = excluded.title,
                    content = excluded.content
            ''', (note_id, path, title, content))

            # Handle tags
            if tags:
                # Remove old tags
                cursor.execute('DELETE FROM note_tags WHERE note_id = ?', (note_id,))

                for tag_name in tags:
                    # Insert tag if it doesn't exist
                    cursor.execute('''
                        INSERT OR IGNORE INTO tags (name) VALUES (?)
                    ''', (tag_name,))
                    cursor.execute('SELECT id FROM tags WHERE name = ?', (tag_name,))
                    tag_id = cursor.fetchone()[0]

                    # Link note and tag
                    cursor.execute('''
                        INSERT OR IGNORE INTO note_tags (note_id, tag_id) VALUES (?, ?)
                    ''', (note_id, tag_id))

            return note_id

    def delete_note(self, path):
        """Delete a note from the database."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT id FROM notes WHERE path = ?', (path,))
            result = cursor.fetchone()

            if result:
                note_id = result[0]
                cursor.execute('DELETE FROM notes WHERE id = ?', (note_id,))
                cursor.execute('DELETE FROM notes_fts WHERE rowid = ?', (note_id,))
                cursor.execute('DELETE FROM note_tags WHERE note_id = ?', (note_id,))
                cursor.execute('DELETE FROM backlinks WHERE source_note_id = ?', (note_id,))

    def search_notes(self, query, limit=50):
        """Search notes using full-text search."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT n.path, n.title, n.folder, n.modified_at,
                       snippet(notes_fts, 2, '<mark>', '</mark>', '...', 32) as snippet
                FROM notes_fts
                JOIN notes n ON notes_fts.rowid = n.id
                WHERE notes_fts MATCH ?
                ORDER BY rank
                LIMIT ?
            ''', (query, limit))

            return [dict(row) for row in cursor.fetchall()]

    def get_all_notes(self):
        """Get all notes."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT path, title, folder, created_at, modified_at
                FROM notes
                ORDER BY modified_at DESC
            ''')
            return [dict(row) for row in cursor.fetchall()]

    def get_note_tags(self, note_path):
        """Get tags for a specific note."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT t.name
                FROM tags t
                JOIN note_tags nt ON t.id = nt.tag_id
                JOIN notes n ON nt.note_id = n.id
                WHERE n.path = ?
            ''', (note_path,))
            return [row[0] for row in cursor.fetchall()]

    def get_all_tags(self):
        """Get all tags with note counts."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT t.name, COUNT(nt.note_id) as count
                FROM tags t
                LEFT JOIN note_tags nt ON t.id = nt.tag_id
                GROUP BY t.name
                ORDER BY count DESC, t.name
            ''')
            return [dict(row) for row in cursor.fetchall()]

    def get_notes_by_tag(self, tag_name):
        """Get all notes with a specific tag."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT n.path, n.title, n.folder, n.modified_at
                FROM notes n
                JOIN note_tags nt ON n.id = nt.note_id
                JOIN tags t ON nt.tag_id = t.id
                WHERE t.name = ?
                ORDER BY n.modified_at DESC
            ''', (tag_name,))
            return [dict(row) for row in cursor.fetchall()]

    def index_backlinks(self, source_path, backlinks):
        """Index backlinks for a note."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Get source note ID
            cursor.execute('SELECT id FROM notes WHERE path = ?', (source_path,))
            result = cursor.fetchone()
            if not result:
                return

            source_id = result[0]

            # Remove old backlinks
            cursor.execute('DELETE FROM backlinks WHERE source_note_id = ?', (source_id,))

            # Add new backlinks
            for link in backlinks:
                cursor.execute('''
                    INSERT INTO backlinks (source_note_id, target_note_path, link_text)
                    VALUES (?, ?, ?)
                ''', (source_id, link['target'], link['text']))

    def get_backlinks(self, note_path):
        """Get all notes that link to this note."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT n.path, n.title, b.link_text
                FROM backlinks b
                JOIN notes n ON b.source_note_id = n.id
                WHERE b.target_note_path = ?
                ORDER BY n.title
            ''', (note_path,))
            return [dict(row) for row in cursor.fetchall()]
