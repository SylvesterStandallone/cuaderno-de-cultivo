const API = {
    async fetchJSON(url, options = {}) {
        const request = window.apiFetch || fetch;
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        const response = await request(url, { ...options, headers });
        if (!response.ok) {
            const detail = await response.text().catch(() => '');
            throw new Error(`API Error: ${response.status}${detail ? ` - ${detail}` : ''}`);
        }
        if (response.status === 204) {
            return null;
        }
        return response.json();
    },
    get(url) { return this.fetchJSON(url); },
    post(url, data) { return this.fetchJSON(url, { method: 'POST', body: JSON.stringify(data) }); },
    put(url, data) { return this.fetchJSON(url, { method: 'PUT', body: JSON.stringify(data) }); },
    delete(url) { return this.fetchJSON(url, { method: 'DELETE' }); }
};
