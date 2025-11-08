# Markdown Notes Organizer

A powerful local note management system that allows you to write, link, and organize notes in Markdown format. Built for privacy and performance with full offline functionality.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## Features

### Core Functionality
- **Markdown Editor**: Write notes in Markdown with syntax support
- **Live Preview**: Real-time rendering of Markdown content
- **Full-Text Search**: Fast search across all notes using SQLite FTS5
- **Wiki-Style Links**: Create connections between notes using `[[note-name]]` syntax
- **Automatic Backlinks**: See which notes link to the current note
- **Folder Organization**: Organize notes in a hierarchical folder structure
- **Tag System**: Categorize notes with tags for easy filtering
- **Dark/Light Themes**: Toggle between themes for comfortable reading

### Advanced Features
- **Auto-save**: Automatic saving after 3 seconds of inactivity
- **Split-Pane View**: Edit and preview simultaneously
- **Responsive Design**: Works on desktop and mobile devices
- **Offline-First**: All data stored locally, no internet required
- **Fast Indexing**: SQLite database for instant search and filtering
- **Keyboard Shortcuts**: `Ctrl/Cmd + S` to save

## Screenshots

### Light Theme
The application features a clean, modern interface with intuitive navigation.

### Dark Theme
Easy on the eyes for extended writing sessions.

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/markdown-notes-organizer.git
   cd markdown-notes-organizer
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv

   # On Windows
   venv\Scripts\activate

   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   Navigate to `http://127.0.0.1:5000`

## Usage

### Creating Notes

1. Click the **+ (New Note)** button in the header
2. Enter a note name and optional folder path
3. Click **Create**
4. Start writing in Markdown format

### Organizing Notes

**Folders:**
- Create folders using the **+ folder** button in the sidebar
- Organize notes hierarchically: `project/documentation/setup.md`
- Browse folders in the folder tree view

**Tags:**
- Add tags in the tags input field (comma-separated)
- Click tags in the sidebar to filter notes
- View tag cloud with usage counts

### Linking Notes

Use wiki-style links to connect notes:

```markdown
Check out my [[other-note]] for more information.

You can also use custom text: [[note-name|custom link text]]
```

The system automatically:
- Tracks all links between notes
- Shows backlinks in the backlinks panel
- Highlights linked notes in preview

### Searching

1. Use the search bar in the header
2. Search queries match:
   - Note titles (highest priority)
   - Note content
   - Tags
3. Results show relevant snippets with highlighted matches

### Keyboard Shortcuts

- `Ctrl/Cmd + S`: Save current note
- Click note in sidebar: Open note
- Click tag: Filter by tag

### View Modes

Toggle between three view modes:
- **Split**: Editor and preview side-by-side
- **Edit**: Editor only
- **Preview**: Preview only

## Project Structure

```
markdown-notes-organizer/
├── app.py                  # Main Flask application
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── models/
│   ├── database.py        # SQLite database handling
│   └── note.py           # Note model and file operations
├── utils/
│   ├── backlinks.py      # Wiki-link parsing and backlink detection
│   └── search.py         # Search functionality
├── static/
│   ├── css/
│   │   └── style.css     # Application styles with theme support
│   └── js/
│       ├── app.js        # Main application logic
│       ├── editor.js     # Editor functionality
│       └── theme.js      # Theme management
├── templates/
│   └── index.html        # Main UI template
└── notes/                # Your markdown notes (git-ignored)
```

## Technical Details

### Architecture

**Backend:**
- **Flask**: Lightweight Python web framework
- **SQLite**: Database for indexing and full-text search
- **FTS5**: SQLite full-text search extension for fast queries
- **markdown2**: Markdown to HTML rendering

**Frontend:**
- **Vanilla JavaScript**: No framework dependencies
- **CSS Variables**: Dynamic theming
- **LocalStorage**: Theme preference persistence

**Storage:**
- **File-based**: Notes stored as `.md` files
- **Frontmatter**: Metadata stored in YAML frontmatter
- **Database indexing**: For search and relationships

### Data Format

Notes are stored as markdown files with YAML frontmatter:

```markdown
---
title: My Note
tags:
  - important
  - project
---

# My Note

Note content here...

Links: [[other-note]]
```

### Database Schema

**Tables:**
- `notes`: Note metadata and content index
- `tags`: Tag definitions
- `note_tags`: Many-to-many relationship
- `backlinks`: Wiki-link relationships
- `notes_fts`: Full-text search virtual table

### API Endpoints

**Notes:**
- `GET /api/notes` - List all notes
- `GET /api/notes/<path>` - Get specific note
- `POST /api/notes` - Create note
- `PUT /api/notes/<path>` - Update note
- `DELETE /api/notes/<path>` - Delete note

**Search:**
- `GET /api/search?q=<query>` - Search notes

**Tags:**
- `GET /api/tags` - List all tags
- `GET /api/tags/<name>/notes` - Get notes by tag

**Folders:**
- `GET /api/folders` - Get folder structure
- `POST /api/folders` - Create folder

**Utilities:**
- `POST /api/render` - Render markdown to HTML
- `GET /api/backlinks/<path>` - Get backlinks for note
- `POST /api/reindex` - Reindex all notes

## Configuration

Edit `config.py` to customize:

```python
# Notes storage directory
NOTES_DIR = 'notes'

# Server settings
HOST = '127.0.0.1'
PORT = 5000
DEBUG = True

# Search results limit
SEARCH_RESULTS_LIMIT = 50
```

Environment variables:
- `HOST`: Server host (default: 127.0.0.1)
- `PORT`: Server port (default: 5000)
- `DEBUG`: Debug mode (default: True)

## Use Cases

### Personal Knowledge Base
- Store research notes, ideas, and documentation
- Link related concepts together
- Quick search across all knowledge

### Project Documentation
- Organize documentation by folder
- Link between different docs
- Tag by topic or component

### Daily Journal
- Create daily notes
- Link to related entries
- Search past entries

### Study Notes
- Organize by subject
- Create concept maps with links
- Tag by topic for exam prep

## Tips and Best Practices

1. **Use Descriptive Names**: Make note names clear and searchable
2. **Link Liberally**: Create connections between related notes
3. **Tag Consistently**: Develop a consistent tagging scheme
4. **Regular Backups**: Backup the `notes/` folder regularly
5. **Folder Structure**: Keep folders shallow (2-3 levels max)
6. **Search First**: Use search before creating duplicate notes

## Troubleshooting

### Notes not appearing
- Check the `notes/` directory exists
- Ensure notes have `.md` extension
- Click "Reindex" to rebuild the database

### Search not working
- Ensure database file has write permissions
- Try reindexing: `POST /api/reindex`

### Theme not persisting
- Check browser localStorage is enabled
- Clear browser cache and reload

## Development

### Running in Development Mode

```bash
# Enable debug mode
export DEBUG=True  # Linux/Mac
set DEBUG=True     # Windows

python app.py
```

### Running Tests

```bash
# Install dev dependencies
pip install pytest pytest-flask

# Run tests
pytest
```

## Future Enhancements

Potential features for future versions:
- [ ] Note templates
- [ ] Export to PDF/HTML
- [ ] Graph view of note connections
- [ ] Note versioning/history
- [ ] Collaborative editing
- [ ] Mobile app
- [ ] Cloud sync option
- [ ] Plugin system

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with [Flask](https://flask.palletsprojects.com/)
- Markdown parsing by [markdown2](https://github.com/trentm/python-markdown2)
- Icons from [Font Awesome](https://fontawesome.com/)

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation
- Review closed issues for solutions

---

**Enjoy organizing your notes!** 📝
