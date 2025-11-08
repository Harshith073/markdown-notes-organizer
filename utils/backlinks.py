"""Backlink detection and wiki-link parsing."""
import re


class BacklinkParser:
    """Parse and detect backlinks in markdown content."""

    # Pattern for wiki-style links: [[note-name]] or [[note-name|display text]]
    WIKI_LINK_PATTERN = r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]'

    @staticmethod
    def extract_links(content):
        """
        Extract all wiki-style links from content.

        Returns:
            List of dicts with 'target' and 'text' keys
        """
        links = []
        for match in re.finditer(BacklinkParser.WIKI_LINK_PATTERN, content):
            target = match.group(1).strip()
            display_text = match.group(2).strip() if match.group(2) else target

            # Normalize target path
            if not target.endswith('.md'):
                target = f"{target}.md"

            links.append({
                'target': target,
                'text': display_text
            })

        return links

    @staticmethod
    def render_links(content, base_url=''):
        """
        Convert wiki-style links to HTML links.

        Args:
            content: Markdown content with wiki-style links
            base_url: Base URL for links (optional)

        Returns:
            Content with wiki links converted to markdown links
        """
        def replace_link(match):
            target = match.group(1).strip()
            display_text = match.group(2).strip() if match.group(2) else target

            # Normalize target path
            note_path = target if target.endswith('.md') else f"{target}.md"

            # Create markdown link
            return f'[{display_text}]({base_url}#{note_path})'

        return re.sub(BacklinkParser.WIKI_LINK_PATTERN, replace_link, content)

    @staticmethod
    def find_broken_links(content, existing_notes):
        """
        Find links that point to non-existent notes.

        Args:
            content: Markdown content
            existing_notes: List of existing note paths

        Returns:
            List of broken link targets
        """
        links = BacklinkParser.extract_links(content)
        existing_set = set(existing_notes)
        broken = []

        for link in links:
            if link['target'] not in existing_set:
                broken.append(link['target'])

        return broken

    @staticmethod
    def suggest_links(content, existing_notes, min_word_length=3):
        """
        Suggest potential links based on note titles.

        Args:
            content: Markdown content
            existing_notes: Dict mapping note paths to titles
            min_word_length: Minimum word length to suggest

        Returns:
            List of suggested note titles found in content
        """
        suggestions = []

        for note_path, title in existing_notes.items():
            # Skip short titles
            if len(title) < min_word_length:
                continue

            # Check if title appears in content (case-insensitive)
            pattern = r'\b' + re.escape(title) + r'\b'
            if re.search(pattern, content, re.IGNORECASE):
                # Make sure it's not already linked
                if not re.search(r'\[\[' + re.escape(title) + r'(?:\|[^\]]+)?\]\]', content):
                    suggestions.append({
                        'title': title,
                        'path': note_path
                    })

        return suggestions
