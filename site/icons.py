"""Small inline UI symbols, inheriting the surrounding text color."""

PATHS = {
    "search": '<circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
    "moon": '<path d="M21 13A9 9 0 1 1 11 3a8 8 0 0 0 10 10Z"/>',
    "github": '<path stroke="none" fill="currentColor" d="M12 .7a11.6 11.6 0 0 0-3.67 22.6c.58.11.79-.25.79-.56v-2.16c-3.22.7-3.9-1.37-3.9-1.37-.53-1.34-1.29-1.7-1.29-1.7-1.05-.72.08-.71.08-.71 1.16.08 1.77 1.19 1.77 1.19 1.04 1.77 2.71 1.26 3.38.96.1-.75.4-1.26.73-1.55-2.57-.29-5.28-1.29-5.28-5.73 0-1.27.45-2.3 1.19-3.11-.12-.3-.52-1.48.12-3.07 0 0 .97-.31 3.19 1.19a11.1 11.1 0 0 1 5.8 0c2.21-1.5 3.19-1.19 3.19-1.19.63 1.59.24 2.77.12 3.07a4.48 4.48 0 0 1 1.18 3.11c0 4.45-2.71 5.43-5.29 5.72.42.36.79 1.06.79 2.14v3.21c0 .31.21.68.8.56A11.6 11.6 0 0 0 12 .7"/>',
    "menu": '<path d="M3 6h18M3 12h18M3 18h18"/>',
    "close": '<path d="M5 5l14 14M5 19 19 5"/>',
    "arrow": '<path d="M3 12h17m-7-7 7 7-7 7"/>',
    "up": '<path d="M5 19 19 5M6 5h13v13"/>',
    "next": '<path d="m9 5 7 7-7 7"/>',
    "book": '<path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/>',
    "tools": '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M8 7V4q0-1 1-1h6q1 0 1 1v3M2 12h20m-14-1v3m8-3v3"/>',
    "calculator": '<rect x="4" y="2" width="16" height="20" rx="3"/><path d="M8 7h8m-8 5h.1m4 0h.1m4 0h.1M8 17h.1m4 0h.1m4 0h.1"/>',
    "chart": '<path d="M3 3v18h18M8 16v-6m5 6V5m5 11v-4"/>',
    "percent": '<circle cx="6.5" cy="6.5" r="3"/><circle cx="17.5" cy="17.5" r="3"/><path d="M4 20 20 4"/>',
    "list": '<path d="M9 6h12M9 12h12M9 18h12M3 6h1m-1 6h1m-1 6h1"/>',
}


def icon(name):
    return f'<svg class="icon {name}" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">{PATHS[name]}</svg>'
