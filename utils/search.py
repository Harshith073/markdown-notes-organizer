"""Search utilities for notes."""
import re
from models.note import Note


class SearchEngine:
    """Handle search operations."""

    @staticmethod
    def simple_search(query, notes):
        """
        Perform a simple text search across notes.

        Args:
            query: Search query string
            notes: List of note paths

        Returns:
            List of matching notes with relevance scores
        """
        results = []
        query_lower = query.lower()
        query_words = query_lower.split()

        for note_path in notes:
            note = Note.from_file(note_path)
            if not note:
                continue

            score = 0
            matches = []

            # Search in title (higher weight)
            title_lower = note.title.lower()
            if query_lower in title_lower:
                score += 10
                matches.append(('title', note.title))

            for word in query_words:
                if word in title_lower:
                    score += 5

            # Search in content
            content_lower = note.content.lower()
            if query_lower in content_lower:
                score += 3
                # Extract snippet
                snippet = SearchEngine._extract_snippet(note.content, query)
                matches.append(('content', snippet))

            for word in query_words:
                count = content_lower.count(word)
                score += count

            # Search in tags
            for tag in note.tags:
                if query_lower in tag.lower():
                    score += 7
                    matches.append(('tag', tag))

            if score > 0:
                results.append({
                    'path': note_path,
                    'title': note.title,
                    'folder': note.get_folder(),
                    'score': score,
                    'matches': matches,
                    'tags': note.tags
                })

        # Sort by score descending
        results.sort(key=lambda x: x['score'], reverse=True)
        return results

    @staticmethod
    def _extract_snippet(content, query, context_length=100):
        """Extract a snippet of text around the query match."""
        query_lower = query.lower()
        content_lower = content.lower()

        # Find first occurrence
        pos = content_lower.find(query_lower)
        if pos == -1:
            # Return beginning of content
            return content[:context_length] + ('...' if len(content) > context_length else '')

        # Extract context around match
        start = max(0, pos - context_length // 2)
        end = min(len(content), pos + len(query) + context_length // 2)

        snippet = content[start:end]

        # Add ellipsis
        if start > 0:
            snippet = '...' + snippet
        if end < len(content):
            snippet = snippet + '...'

        # Highlight the match
        snippet = re.sub(
            f'({re.escape(query)})',
            r'<mark>\1</mark>',
            snippet,
            flags=re.IGNORECASE
        )

        return snippet

    @staticmethod
    def filter_by_tag(notes, tag):
        """
        Filter notes by tag.

        Args:
            notes: List of note paths
            tag: Tag to filter by

        Returns:
            List of note paths with the specified tag
        """
        filtered = []

        for note_path in notes:
            note = Note.from_file(note_path)
            if note and tag in note.tags:
                filtered.append(note_path)

        return filtered

    @staticmethod
    def filter_by_folder(notes, folder):
        """
        Filter notes by folder.

        Args:
            notes: List of note paths
            folder: Folder path to filter by

        Returns:
            List of note paths in the specified folder
        """
        filtered = []

        for note_path in notes:
            note = Note.from_file(note_path)
            if note and note.get_folder() == folder:
                filtered.append(note_path)

        return filtered
