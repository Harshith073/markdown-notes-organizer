/**
 * Main application logic
 */

class NotesApp {
    constructor() {
        this.currentNote = null;
        this.notes = [];
        this.tags = [];
        this.searchResults = null;

        this.init();
    }

    async init() {
        this.setupEventListeners();
        await this.loadNotes();
        await this.loadTags();
        await this.loadFolderStructure();
    }

    setupEventListeners() {
        // New note button
        document.getElementById('newNoteBtn').addEventListener('click', () => this.createNewNote());
        document.getElementById('welcomeNewNote').addEventListener('click', () => this.createNewNote());

        // Search
        const searchInput = document.getElementById('searchInput');
        const clearSearch = document.getElementById('clearSearch');

        let searchTimeout;
        searchInput.addEventListener('input', (e) => {
            clearTimeout(searchTimeout);
            const query = e.target.value.trim();

            if (query) {
                clearSearch.style.display = 'block';
                searchTimeout = setTimeout(() => this.search(query), 300);
            } else {
                clearSearch.style.display = 'none';
                this.searchResults = null;
                this.loadNotes();
            }
        });

        clearSearch.addEventListener('click', () => {
            searchInput.value = '';
            clearSearch.style.display = 'none';
            this.searchResults = null;
            this.loadNotes();
        });

        // Sidebar tabs
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const tab = e.currentTarget.dataset.tab;
                this.switchTab(tab);
            });
        });

        // New folder button
        document.getElementById('newFolderBtn').addEventListener('click', () => this.createNewFolder());
    }

    switchTab(tab) {
        // Update tab buttons
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.tab === tab);
        });

        // Update tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            const contentId = tab === 'files' ? 'filesTab' : 'tagsTab';
            content.classList.toggle('active', content.id === contentId);
        });
    }

    async loadNotes() {
        try {
            const response = await fetch('/api/notes');
            const data = await response.json();

            if (data.success) {
                this.notes = data.notes;
                this.renderNotesList(this.notes);
            }
        } catch (error) {
            console.error('Error loading notes:', error);
            this.showError('Failed to load notes');
        }
    }

    renderNotesList(notes) {
        const container = document.getElementById('notesList');

        if (!notes || notes.length === 0) {
            container.innerHTML = '<p class="empty-state">No notes yet</p>';
            return;
        }

        container.innerHTML = notes.map(note => `
            <div class="note-item ${this.currentNote?.path === note.path ? 'active' : ''}"
                 data-path="${note.path}">
                <div class="note-item-title">${this.escapeHtml(note.title)}</div>
                <div class="note-item-meta">
                    <span>${note.folder || 'Root'}</span>
                    <span>${this.formatDate(note.modified_at)}</span>
                </div>
            </div>
        `).join('');

        // Add click listeners
        container.querySelectorAll('.note-item').forEach(item => {
            item.addEventListener('click', () => {
                this.loadNote(item.dataset.path);
            });
        });
    }

    async loadTags() {
        try {
            const response = await fetch('/api/tags');
            const data = await response.json();

            if (data.success) {
                this.tags = data.tags;
                this.renderTagsList(this.tags);
            }
        } catch (error) {
            console.error('Error loading tags:', error);
        }
    }

    renderTagsList(tags) {
        const container = document.getElementById('tagsList');

        if (!tags || tags.length === 0) {
            container.innerHTML = '<p class="empty-state">No tags yet</p>';
            return;
        }

        container.innerHTML = tags.map(tag => `
            <div class="tag-item" data-tag="${tag.name}">
                <i class="fas fa-tag"></i>
                <span>${this.escapeHtml(tag.name)}</span>
                <span class="tag-count">${tag.count}</span>
            </div>
        `).join('');

        // Add click listeners
        container.querySelectorAll('.tag-item').forEach(item => {
            item.addEventListener('click', async () => {
                await this.filterByTag(item.dataset.tag);
            });
        });
    }

    async filterByTag(tagName) {
        try {
            const response = await fetch(`/api/tags/${encodeURIComponent(tagName)}/notes`);
            const data = await response.json();

            if (data.success) {
                this.switchTab('files');
                this.renderNotesList(data.notes);
            }
        } catch (error) {
            console.error('Error filtering by tag:', error);
        }
    }

    async loadFolderStructure() {
        try {
            const response = await fetch('/api/folders');
            const data = await response.json();

            if (data.success) {
                this.renderFolderTree(data.structure);
            }
        } catch (error) {
            console.error('Error loading folders:', error);
        }
    }

    renderFolderTree(structure) {
        const container = document.getElementById('folderTree');
        container.innerHTML = this.buildTreeHTML(structure);
    }

    buildTreeHTML(node) {
        if (!node.children || node.children.length === 0) {
            return '';
        }

        return `
            <div class="tree-children">
                ${node.children.map(child => {
                    if (child.type === 'folder') {
                        return `
                            <div class="tree-folder">
                                <div class="tree-item" data-path="${child.path}">
                                    <i class="fas fa-folder"></i>
                                    <span>${this.escapeHtml(child.name)}</span>
                                </div>
                                ${this.buildTreeHTML(child)}
                            </div>
                        `;
                    }
                    return '';
                }).join('')}
            </div>
        `;
    }

    async search(query) {
        try {
            const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
            const data = await response.json();

            if (data.success) {
                this.searchResults = data.results;
                this.renderSearchResults(data.results);
            }
        } catch (error) {
            console.error('Error searching:', error);
        }
    }

    renderSearchResults(results) {
        const container = document.getElementById('notesList');

        if (!results || results.length === 0) {
            container.innerHTML = '<p class="empty-state">No results found</p>';
            return;
        }

        container.innerHTML = results.map(result => `
            <div class="note-item ${this.currentNote?.path === result.path ? 'active' : ''}"
                 data-path="${result.path}">
                <div class="note-item-title">${this.escapeHtml(result.title)}</div>
                <div class="note-item-meta">
                    <span>${result.folder || 'Root'}</span>
                </div>
                ${result.snippet ? `<div style="font-size: 0.85rem; margin-top: 0.5rem; color: var(--text-secondary);">${result.snippet}</div>` : ''}
            </div>
        `).join('');

        // Add click listeners
        container.querySelectorAll('.note-item').forEach(item => {
            item.addEventListener('click', () => {
                this.loadNote(item.dataset.path);
            });
        });
    }

    async loadNote(path) {
        try {
            const response = await fetch(`/api/notes/${encodeURIComponent(path)}`);
            const data = await response.json();

            if (data.success) {
                this.currentNote = data.note;
                this.showEditor();
                window.editor.loadNote(data.note);

                // Update active state in notes list
                document.querySelectorAll('.note-item').forEach(item => {
                    item.classList.toggle('active', item.dataset.path === path);
                });
            }
        } catch (error) {
            console.error('Error loading note:', error);
            this.showError('Failed to load note');
        }
    }

    async createNewNote() {
        const modal = this.showModal('Create New Note', `
            <div class="form-group">
                <label>Note Name</label>
                <input type="text" id="newNoteName" placeholder="my-note">
            </div>
            <div class="form-group">
                <label>Folder (optional)</label>
                <input type="text" id="newNoteFolder" placeholder="folder/subfolder">
            </div>
        `, [
            {
                text: 'Cancel',
                onClick: () => this.hideModal()
            },
            {
                text: 'Create',
                primary: true,
                onClick: async () => {
                    const name = document.getElementById('newNoteName').value.trim();
                    const folder = document.getElementById('newNoteFolder').value.trim();

                    if (!name) {
                        alert('Please enter a note name');
                        return;
                    }

                    let path = name;
                    if (!path.endsWith('.md')) {
                        path += '.md';
                    }
                    if (folder) {
                        path = `${folder}/${path}`;
                    }

                    try {
                        const response = await fetch('/api/notes', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({
                                path: path,
                                title: name,
                                content: `# ${name}\n\n`,
                                tags: []
                            })
                        });

                        const data = await response.json();

                        if (data.success) {
                            this.hideModal();
                            await this.loadNotes();
                            await this.loadFolderStructure();
                            await this.loadNote(path);
                        } else {
                            alert(data.error || 'Failed to create note');
                        }
                    } catch (error) {
                        console.error('Error creating note:', error);
                        alert('Failed to create note');
                    }
                }
            }
        ]);
    }

    async createNewFolder() {
        this.showModal('Create New Folder', `
            <div class="form-group">
                <label>Folder Path</label>
                <input type="text" id="newFolderPath" placeholder="folder/subfolder">
            </div>
        `, [
            {
                text: 'Cancel',
                onClick: () => this.hideModal()
            },
            {
                text: 'Create',
                primary: true,
                onClick: async () => {
                    const path = document.getElementById('newFolderPath').value.trim();

                    if (!path) {
                        alert('Please enter a folder path');
                        return;
                    }

                    try {
                        const response = await fetch('/api/folders', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({ path })
                        });

                        const data = await response.json();

                        if (data.success) {
                            this.hideModal();
                            await this.loadFolderStructure();
                        } else {
                            alert(data.error || 'Failed to create folder');
                        }
                    } catch (error) {
                        console.error('Error creating folder:', error);
                        alert('Failed to create folder');
                    }
                }
            }
        ]);
    }

    showEditor() {
        document.getElementById('welcomeScreen').style.display = 'none';
        document.getElementById('editorScreen').style.display = 'flex';
    }

    showModal(title, body, actions = []) {
        const modal = document.getElementById('modal');
        const modalTitle = document.getElementById('modalTitle');
        const modalBody = document.getElementById('modalBody');
        const modalFooter = document.getElementById('modalFooter');

        modalTitle.textContent = title;
        modalBody.innerHTML = body;
        modalFooter.innerHTML = actions.map(action => `
            <button class="btn ${action.primary ? 'btn-primary' : ''}" data-action="${action.text}">
                ${action.text}
            </button>
        `).join('');

        // Add action listeners
        actions.forEach(action => {
            const btn = modalFooter.querySelector(`[data-action="${action.text}"]`);
            if (btn && action.onClick) {
                btn.addEventListener('click', action.onClick);
            }
        });

        // Close button
        modal.querySelector('.modal-close').addEventListener('click', () => this.hideModal());

        modal.style.display = 'flex';
    }

    hideModal() {
        const modal = document.getElementById('modal');
        modal.style.display = 'none';
    }

    showError(message) {
        // Simple error display - could be enhanced with a toast notification
        alert(message);
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    formatDate(dateString) {
        const date = new Date(dateString);
        const now = new Date();
        const diffMs = now - date;
        const diffMins = Math.floor(diffMs / 60000);
        const diffHours = Math.floor(diffMs / 3600000);
        const diffDays = Math.floor(diffMs / 86400000);

        if (diffMins < 1) return 'Just now';
        if (diffMins < 60) return `${diffMins}m ago`;
        if (diffHours < 24) return `${diffHours}h ago`;
        if (diffDays < 7) return `${diffDays}d ago`;

        return date.toLocaleDateString();
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new NotesApp();
});
