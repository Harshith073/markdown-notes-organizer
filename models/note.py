"""Note model and file operations."""
import os
import re
from datetime import datetime
from pathlib import Path
import frontmatter
from config import Config


class Note:
    """Represents a markdown note."""

    def __init__(self, path, title="", content="", tags=None, metadata=None):
        """Initialize a note."""
        self.path = path
        self.title = title
        self.content = content
        self.tags = tags or []
        self.metadata = metadata or {}

    @classmethod
    def from_file(cls, relative_path):
        """Load a note from a file."""
        full_path = os.path.join(Config.NOTES_DIR, relative_path)

        if not os.path.exists(full_path):
            return None

        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                post = frontmatter.load(f)

            # Extract metadata
            title = post.get('title', cls._extract_title_from_content(post.content))
            tags = post.get('tags', [])
            if isinstance(tags, str):
                tags = [t.strip() for t in tags.split(',')]

            return cls(
                path=relative_path,
                title=title,
                content=post.content,
                tags=tags,
                metadata=post.metadata
            )
        except Exception as e:
            print(f"Error loading note {relative_path}: {e}")
            return None

    @classmethod
    def _extract_title_from_content(cls, content):
        """Extract title from first heading or first line."""
        lines = content.strip().split('\n')
        for line in lines:
            # Check for markdown heading
            match = re.match(r'^#+\s+(.+)$', line)
            if match:
                return match.group(1)
            # Use first non-empty line
            if line.strip():
                return line.strip()[:100]  # Limit length
        return "Untitled"

    def save(self):
        """Save note to file."""
        full_path = os.path.join(Config.NOTES_DIR, self.path)

        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(full_path), exist_ok=True)

        # Prepare frontmatter
        post = frontmatter.Post(self.content)
        post['title'] = self.title
        if self.tags:
            post['tags'] = self.tags

        # Add any additional metadata
        for key, value in self.metadata.items():
            if key not in ['title', 'tags']:
                post[key] = value

        # Write to file
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(frontmatter.dumps(post))

        return True

    def delete(self):
        """Delete note file."""
        full_path = os.path.join(Config.NOTES_DIR, self.path)
        if os.path.exists(full_path):
            os.remove(full_path)
            # Remove empty parent directories
            self._cleanup_empty_dirs(os.path.dirname(full_path))
            return True
        return False

    @staticmethod
    def _cleanup_empty_dirs(dir_path):
        """Remove empty directories."""
        if dir_path == Config.NOTES_DIR:
            return
        try:
            if not os.listdir(dir_path):
                os.rmdir(dir_path)
                Note._cleanup_empty_dirs(os.path.dirname(dir_path))
        except OSError:
            pass

    def get_folder(self):
        """Get the folder path of the note."""
        return os.path.dirname(self.path) if '/' in self.path else ''

    @staticmethod
    def list_all():
        """List all notes in the notes directory."""
        notes = []
        notes_dir = Config.NOTES_DIR

        for root, dirs, files in os.walk(notes_dir):
            for file in files:
                if file.endswith(('.md', '.markdown')):
                    full_path = os.path.join(root, file)
                    relative_path = os.path.relpath(full_path, notes_dir)
                    notes.append(relative_path)

        return notes

    @staticmethod
    def get_folder_structure():
        """Get the folder structure as a tree."""
        notes_dir = Config.NOTES_DIR
        structure = {'name': 'notes', 'type': 'folder', 'path': '', 'children': []}

        def add_to_tree(tree, parts, is_file=False):
            if not parts:
                return

            part = parts[0]
            # Find or create child
            child = None
            for c in tree['children']:
                if c['name'] == part:
                    child = c
                    break

            if child is None:
                path_parts = []
                current = tree
                while current.get('path') is not None:
                    if current['path']:
                        path_parts.insert(0, current['name'])
                    current = current.get('parent', {})

                path_parts.append(part)
                child_path = '/'.join(path_parts) if path_parts[0] != 'notes' else '/'.join(path_parts[1:])

                child = {
                    'name': part,
                    'type': 'file' if is_file and len(parts) == 1 else 'folder',
                    'path': child_path,
                    'children': [] if not is_file or len(parts) > 1 else None,
                    'parent': tree
                }
                tree['children'].append(child)

            if len(parts) > 1:
                add_to_tree(child, parts[1:], is_file)

        # Build tree from files
        for note_path in Note.list_all():
            parts = note_path.split(os.sep)
            add_to_tree(structure, parts, is_file=True)

        # Clean up parent references
        def clean_tree(node):
            if 'parent' in node:
                del node['parent']
            if node['children'] is not None:
                for child in node['children']:
                    clean_tree(child)

        clean_tree(structure)
        return structure

    @staticmethod
    def create_folder(folder_path):
        """Create a new folder."""
        full_path = os.path.join(Config.NOTES_DIR, folder_path)
        os.makedirs(full_path, exist_ok=True)
        return True

    @staticmethod
    def delete_folder(folder_path):
        """Delete a folder and all its contents."""
        full_path = os.path.join(Config.NOTES_DIR, folder_path)
        if os.path.exists(full_path) and os.path.isdir(full_path):
            import shutil
            shutil.rmtree(full_path)
            return True
        return False
