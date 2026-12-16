from urllib.parse import urlsplit, quote_plus


def destination(value):
    text = value.strip()
    if not text:
        return None
    if not any(c.isspace() for c in text):
        explicit = '://' in text
        url = text if explicit else 'https://' + text
        try:
            parts = urlsplit(url)
            host = parts.hostname
            _ = parts.port
            if (parts.scheme in ('http', 'https') and host and
                    parts.username is None and '\\' not in parts.netloc and
                    (explicit or '.' in host or host == 'localhost' or ':' in host)):
                return url
        except ValueError:
            pass
        if explicit or ':' in text.split('/')[0]:
            raise ValueError('Δώσε έγκυρη διεύθυνση HTTP ή HTTPS.')
    return 'https://duckduckgo.com/?q=' + quote_plus(text)
