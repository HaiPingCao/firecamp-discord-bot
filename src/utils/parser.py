from urllib.parse import urlparse, parse_qs


YOUTUBE_HOSTS = {
    "www.youtube.com",
    "youtube.com",
    "music.youtube.com",
}


def link_parser(url):
    parsed_url = urlparse(url)
    query_params = parse_qs(parsed_url.query)
    return parsed_url, query_params


def link_type(parsed):
    """
    RD: Radio Playlist
    VP: Video with Playlist
    NP: Normal video link
    UL: User-created Playlist
    NL: Not a YT link
    """
    parsed_url, query_params = parsed

    host = parsed_url.netloc.lower()

    if host not in YOUTUBE_HOSTS:
        return "NL"

    if parsed_url.path == "/watch" and "v" in query_params:
        if "list" in query_params:
            playlist_id = query_params["list"][0]
            return "RD" if playlist_id.startswith("RD") else "VP"

        return "NP"

    if parsed_url.path == "/playlist" and "list" in query_params:
        return "UL"

    return "NL"