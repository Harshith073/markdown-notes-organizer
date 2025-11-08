/**
 * Editor functionality
 */

class Editor {
    constructor() {
        this.currentNote = null;
        this.previewTimeout = null;
        this.autoSaveTimeout = null;
        this.hasUnsavedChanges = false;

        this.init();
    }

    init() {
        this.editor = document.getElementById('noteEditor');
        this.titleInput = document.getElementById('noteTitle');
        this.tagsInput = document.getElementById('tagsInput');
        this.preview = document.getElementById('preview');

        this.setupEventListeners();
    }

    setupEventListeners() {
        // Editor input - live preview and auto-save
        this.editor.addEventListener('input', () => {
            this.hasUnsavedChanges = true;
            this.updatePreview();
            this.scheduleAutoSave();
        });

        // Title input
        this.titleInput.addEventListener('input', () => {
            this.hasUnsavedChanges = true;
            this.scheduleAutoSave();
        });

        // Tags input
        this.tagsInput.addEventListener('input', () => {
            this.hasUnsavedChanges = true;
            this.scheduleAutoSave();
        });

        // Save button
        document.getElementById('saveNoteBtn').addEventListener('click', () => {
            this.saveNote();
        });

        // Delete button
        document.getElementById('deleteNoteBtn').addEventListener('click', () => {
            this.deleteNote();
        });

        // View toggle
        document.querySelectorAll('.toggle-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const view = e.currentTarget.dataset.view;
                this.setView(view);
            });
        });

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + S to save
            if ((e.ctrlKey || e.metaKey) && e.key === 's') {
                e.preventDefault();
                this.saveNote();
            }
        });

        // Warn before leaving with unsaved changes
        window.addEventListener('beforeunload', (e) => {
            if (this.hasUnsavedChanges) {
                e.preventDefault();
                e.returnValue = '';
            }
        });
    }

    loadNote(note) {
        this.currentNote = note;
        this.hasUnsavedChanges = false;

        // Load content
        this.titleInput.value = note.title || '';
        this.editor.value = note.content || '';
        this.tagsInput.value = note.tags ? note.tags.join(', ') : '';

        // Update preview
        this.updatePreview();

        // Load backlinks
        this.renderBacklinks(note.backlinks || []);

        // Focus editor
        this.editor.focus();
    }

    async updatePreview() {
        clearTimeout(this.previewTimeout);

        this.previewTimeout = setTimeout(async () => {
            const content = this.editor.value;

            try {
                const response = await fetch('/api/render', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ content })
                });

                const data = await response.json();

                if (data.success) {
                    this.preview.innerHTML = data.html || '<p class="empty-state">Start writing to see preview...</p>';
                }
            } catch (error) {
                console.error('Error rendering preview:', error);
            }
        }, 300);
    }

    scheduleAutoSave() {
        clearTimeout(this.autoSaveTimeout);

        this.autoSaveTimeout = setTimeout(() => {
            if (this.hasUnsavedChanges) {
                this.saveNote(true);
            }
        }, 3000); // Auto-save after 3 seconds of inactivity
    }

    async saveNote(silent = false) {
        if (!this.currentNote) return;

        const title = this.titleInput.value.trim() || 'Untitled';
        const content = this.editor.value;
        const tagsString = this.tagsInput.value.trim();
        const tags = tagsString ? tagsString.split(',').map(t => t.trim()).filter(t => t) : [];

        try {
            const response = await fetch(`/api/notes/${encodeURIComponent(this.currentNote.path)}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ title, content, tags })
            });

            const data = await response.json();

            if (data.success) {
                this.hasUnsavedChanges = false;
                this.currentNote.title = title;
                this.currentNote.content = content;
                this.currentNote.tags = tags;

                if (!silent) {
                    this.showSaveIndicator();
                }

                // Reload notes list and tags
                window.app.loadNotes();
                window.app.loadTags();

                // Reload backlinks
                const backlinksResponse = await fetch(`/api/backlinks/${encodeURIComponent(this.currentNote.path)}`);
                const backlinksData = await backlinksResponse.json();
                if (backlinksData.success) {
                    this.renderBacklinks(backlinksData.backlinks);
                }
            } else {
                alert(data.error || 'Failed to save note');
            }
        } catch (error) {
            console.error('Error saving note:', error);
            alert('Failed to save note');
        }
    }

    async deleteNote() {
        if (!this.currentNote) return;

        if (!confirm(`Are you sure you want to delete "${this.currentNote.title}"?`)) {
            return;
        }

        try {
            const response = await fetch(`/api/notes/${encodeURIComponent(this.currentNote.path)}`, {
                method: 'DELETE'
            });

            const data = await response.json();

            if (data.success) {
                this.currentNote = null;
                this.hasUnsavedChanges = false;

                // Show welcome screen
                document.getElementById('editorScreen').style.display = 'none';
                document.getElementById('welcomeScreen').style.display = 'flex';

                // Reload notes and folders
                window.app.loadNotes();
                window.app.loadFolderStructure();
                window.app.loadTags();
            } else {
                alert(data.error || 'Failed to delete note');
            }
        } catch (error) {
            console.error('Error deleting note:', error);
            alert('Failed to delete note');
        }
    }

    setView(view) {
        const container = document.querySelector('.editor-container');
        const buttons = document.querySelectorAll('.toggle-btn');

        // Update button states
        buttons.forEach(btn => {
            btn.classList.toggle('active', btn.dataset.view === view);
        });

        // Update view
        container.className = 'editor-container';
        if (view === 'edit') {
            container.classList.add('edit-only');
        } else if (view === 'preview') {
            container.classList.add('preview-only');
        }
    }

    renderBacklinks(backlinks) {
        const container = document.getElementById('backlinksList');

        if (!backlinks || backlinks.length === 0) {
            container.innerHTML = '<p class="empty-state">No backlinks yet</p>';
            return;
        }

        container.innerHTML = backlinks.map(backlink => `
            <div class="backlink-item" data-path="${backlink.path}">
                <div style="font-weight: 500;">${this.escapeHtml(backlink.title)}</div>
                <div style="font-size: 0.85rem; color: var(--text-secondary); margin-top: 0.25rem;">
                    ${this.escapeHtml(backlink.link_text)}
                </div>
            </div>
        `).join('');

        // Add click listeners
        container.querySelectorAll('.backlink-item').forEach(item => {
            item.addEventListener('click', () => {
                window.app.loadNote(item.dataset.path);
            });
        });
    }

    showSaveIndicator() {
        const saveBtn = document.getElementById('saveNoteBtn');
        const icon = saveBtn.querySelector('i');
        const originalClass = icon.className;

        icon.className = 'fas fa-check';
        saveBtn.style.backgroundColor = 'var(--success-color)';

        setTimeout(() => {
            icon.className = originalClass;
            saveBtn.style.backgroundColor = '';
        }, 1500);
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize editor when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.editor = new Editor();
});
