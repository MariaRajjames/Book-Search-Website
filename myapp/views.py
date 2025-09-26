from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_GET
import requests
from django.conf import settings

@require_GET
def index(request):
    # renders the HTML page with search input
    return render(request, 'books/index.html')

@require_GET
def search_books(request):
    q = request.GET.get('q', '').strip()
    if not q:
        return JsonResponse({'items': []})

    google_url = 'https://www.googleapis.com/books/v1/volumes'
    params = {
        'q': q,
        'maxResults': 8,
    }
    # optional: add your API key if you have one:
    api_key = getattr(settings, "GOOGLE_BOOKS_API_KEY", None)
    if api_key:
        params['key'] = api_key

    try:
        resp = requests.get(google_url, params=params, timeout=6)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        return JsonResponse({'error': 'Error fetching from Google Books API.'}, status=500)

    items = []
    for it in data.get('items', []):
        vi = it.get('volumeInfo', {})
        title = vi.get('title', 'No title')
        authors = vi.get('authors', [])  # list or missing
        # prefer thumbnail, fallback to smallThumbnail
        image_links = vi.get('imageLinks', {}) or {}
        thumbnail = image_links.get('thumbnail') or image_links.get('smallThumbnail') or ''
        # Normalize thumbnail (sometimes starts with http:)
        if thumbnail and thumbnail.startswith('http:'):
            thumbnail = thumbnail.replace('http:', 'https:')
        items.append({
            'title': title,
            'authors': authors,
            'thumbnail': thumbnail,
        })

    return JsonResponse({'items': items})

