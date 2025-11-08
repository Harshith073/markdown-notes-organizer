"""Main Flask application for Markdown Notes Organizer."""
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import markdown2
from datetime import datetime

from config import Config
from models.database import Database
from models.note import Note
from utils.backlinks import BacklinkParser
from utils.search import SearchEngine


app = Flask(__name__)
app.config.from_object(Config)
Config.init_app(app)
CORS(app)

# Initialize database
db = Database()


# HTML Routes
@app.route('/')
def index():
    """Render the main application page."""
    return render_template('index.html')


# API Routes - Notes
@app.route('/api/notes', methods=['GET'])
def get_notes():
    """Get all notes."""
    try:
        notes = db.get_all_notes()
        return jsonify({'success': True, 'notes': notes})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/notes/<path:note_path>', methods=['GET'])
def get_note(note_path):
    """Get a specific note."""
    try:
        note = Note.from_file(note_path)
        if not note:
            return jsonify({'success': False, 'error': 'Note not found'}), 404

        # Get backlinks
        backlinks = db.get_backlinks(note_path)

        return jsonify({
            'success': True,
            'note': {
                'path': note.path,
                'title': note.title,
                'content': note.content,
                'tags': note.tags,
                'folder': note.get_folder(),
                'backlinks': backlinks
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/notes', methods=['POST'])
def create_note():
    """Create a new note."""
    try:
        data = request.json
        path = data.get('path')
        title = data.get('title', 'Untitled')
        content = data.get('content', '')
        tags = data.get('tags', [])

        if not path:
            return jsonify({'success': False, 'error': 'Path is required'}), 400

        # Ensure .md extension
        if not path.endswith('.md'):
            path += '.md'

        # Check if note already exists
        if Note.from_file(path):
            return jsonify({'success': False, 'error': 'Note already exists'}), 409

        # Create note
        note = Note(path=path, title=title, content=content, tags=tags)
        note.save()

        # Index in database
        db.index_note(path, title, content, note.get_folder(), tags)

        # Extract and index backlinks
        links = BacklinkParser.extract_links(content)
        db.index_backlinks(path, links)

        return jsonify({'success': True, 'note': {'path': path, 'title': title}})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/notes/<path:note_path>', methods=['PUT'])
def update_note(note_path):
    """Update an existing note."""
    try:
        data = request.json
        title = data.get('title')
        content = data.get('content')
        tags = data.get('tags', [])

        note = Note.from_file(note_path)
        if not note:
            return jsonify({'success': False, 'error': 'Note not found'}), 404

        # Update note
        if title is not None:
            note.title = title
        if content is not None:
            note.content = content
        if tags is not None:
            note.tags = tags

        note.save()

        # Update database index
        db.index_note(note_path, note.title, note.content, note.get_folder(), note.tags)

        # Update backlinks
        links = BacklinkParser.extract_links(note.content)
        db.index_backlinks(note_path, links)

        return jsonify({'success': True, 'note': {'path': note_path, 'title': note.title}})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/notes/<path:note_path>', methods=['DELETE'])
def delete_note(note_path):
    """Delete a note."""
    try:
        note = Note.from_file(note_path)
        if not note:
            return jsonify({'success': False, 'error': 'Note not found'}), 404

        # Delete from filesystem
        note.delete()

        # Delete from database
        db.delete_note(note_path)

        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# API Routes - Rendering
@app.route('/api/render', methods=['POST'])
def render_markdown():
    """Render markdown to HTML."""
    try:
        data = request.json
        content = data.get('content', '')

        # Convert wiki links to markdown links
        content_with_links = BacklinkParser.render_links(content)

        # Render markdown
        html = markdown2.markdown(
            content_with_links,
            extras=['fenced-code-blocks', 'tables', 'strike', 'task_list', 'code-friendly']
        )

        return jsonify({'success': True, 'html': html})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# API Routes - Search
@app.route('/api/search', methods=['GET'])
def search_notes():
    """Search notes."""
    try:
        query = request.args.get('q', '')
        if not query:
            return jsonify({'success': False, 'error': 'Query is required'}), 400

        # Use FTS search
        results = db.search_notes(query, limit=Config.SEARCH_RESULTS_LIMIT)

        return jsonify({'success': True, 'results': results})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# API Routes - Tags
@app.route('/api/tags', methods=['GET'])
def get_tags():
    """Get all tags."""
    try:
        tags = db.get_all_tags()
        return jsonify({'success': True, 'tags': tags})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/tags/<tag_name>/notes', methods=['GET'])
def get_notes_by_tag(tag_name):
    """Get notes by tag."""
    try:
        notes = db.get_notes_by_tag(tag_name)
        return jsonify({'success': True, 'notes': notes})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# API Routes - Folders
@app.route('/api/folders', methods=['GET'])
def get_folder_structure():
    """Get folder structure."""
    try:
        structure = Note.get_folder_structure()
        return jsonify({'success': True, 'structure': structure})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/folders', methods=['POST'])
def create_folder():
    """Create a new folder."""
    try:
        data = request.json
        folder_path = data.get('path')

        if not folder_path:
            return jsonify({'success': False, 'error': 'Path is required'}), 400

        Note.create_folder(folder_path)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/folders/<path:folder_path>', methods=['DELETE'])
def delete_folder(folder_path):
    """Delete a folder."""
    try:
        Note.delete_folder(folder_path)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# API Routes - Backlinks
@app.route('/api/backlinks/<path:note_path>', methods=['GET'])
def get_backlinks(note_path):
    """Get backlinks for a note."""
    try:
        backlinks = db.get_backlinks(note_path)
        return jsonify({'success': True, 'backlinks': backlinks})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# API Routes - Reindex
@app.route('/api/reindex', methods=['POST'])
def reindex_all():
    """Reindex all notes."""
    try:
        notes = Note.list_all()
        count = 0

        for note_path in notes:
            note = Note.from_file(note_path)
            if note:
                # Index note
                db.index_note(
                    note_path,
                    note.title,
                    note.content,
                    note.get_folder(),
                    note.tags
                )

                # Index backlinks
                links = BacklinkParser.extract_links(note.content)
                db.index_backlinks(note_path, links)

                count += 1

        return jsonify({'success': True, 'indexed': count})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# Static file serving
@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serve static files."""
    return send_from_directory('static', filename)


# Error handlers
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    if request.path.startswith('/api/'):
        return jsonify({'success': False, 'error': 'Not found'}), 404
    return render_template('index.html')


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({'success': False, 'error': 'Internal server error'}), 500


if __name__ == '__main__':
    # Create notes directory if it doesn't exist
    os.makedirs(Config.NOTES_DIR, exist_ok=True)

    # Add a .gitkeep file
    gitkeep_path = os.path.join(Config.NOTES_DIR, '.gitkeep')
    if not os.path.exists(gitkeep_path):
        open(gitkeep_path, 'w').close()

    print(f"""
    ╔═══════════════════════════════════════════════════════╗
    ║   Markdown Notes Organizer                            ║
    ║   Running on http://{Config.HOST}:{Config.PORT}           ║
    ║   Press Ctrl+C to quit                                ║
    ╚═══════════════════════════════════════════════════════╝
    """)

    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
