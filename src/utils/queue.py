import random


class Queue(list):
    """
    Track format: [title, youtube_url, duration, sound_url, thumbnail_url]

    Loop modes:
    0 = off
    1 = loop one
    2 = loop all
    """

    LOOP_OFF = 0
    LOOP_ONE = 1
    LOOP_ALL = 2

    def __init__(self):
        super().__init__()
        self.now_playing = -1
        self.loop = self.LOOP_OFF

    @staticmethod
    def is_track(value) -> bool:
        return (
            isinstance(value, (list, tuple))
            and len(value) >= 5
            and isinstance(value[0], str)
            and isinstance(value[1], str)
            and isinstance(value[3], str)
        )

    def add(self, song):
        """
        Supports:
        - queue.add(track)
        - queue.add([track])
        - queue.add([track1, track2])
        """
        if self.is_track(song):
            tracks = [list(song)]
        elif isinstance(song, list):
            tracks = [list(item) for item in song if self.is_track(item)]
        else:
            tracks = []

        self.extend(tracks)
        return tracks
    
    def clear_upcoming(self) -> int:
        """
        Clear only tracks after the currently playing track.
        Keep the current track so the dashboard stays correct.
        """
        if len(self) == 0:
            return 0

        if self.now_playing < 0:
            removed_count = len(self)
            self.clear()
            return removed_count

        start = self.now_playing + 1

        if start >= len(self):
            return 0

        removed_count = len(self[start:])
        del self[start:]

        return removed_count

    def nowplaying(self):
        if 0 <= self.now_playing < len(self):
            return self[self.now_playing]
        return None

    def upcoming(self, limit: int | None = None):
        start = self.now_playing + 1 if self.now_playing >= 0 else 0
        tracks = self[start:]
        return tracks[:limit] if limit is not None else tracks

    def first_upcoming(self):
        tracks = self.upcoming(limit=1)
        return tracks[0] if tracks else None

    def remaining_count(self) -> int:
        if self.now_playing < 0:
            return len(self)
        return max(len(self) - self.now_playing - 1, 0)

    def shuffle(self):
        if len(self) <= 1:
            return

        start = max(self.now_playing + 1, 0)
        upcoming = self[start:]
        random.shuffle(upcoming)
        self[start:] = upcoming

    def previous(self):
        if len(self) == 0:
            return None

        if self.now_playing < 0:
            self.now_playing = 0
            return self[0]

        if self.loop == self.LOOP_ONE:
            return self[self.now_playing]

        if self.loop == self.LOOP_ALL:
            self.now_playing = (self.now_playing - 1) % len(self)
            return self[self.now_playing]

        if self.now_playing == 0:
            return None

        self.now_playing -= 1
        return self[self.now_playing]

    def __next__(self):
        if len(self) == 0:
            self.now_playing = -1
            return None

        if self.now_playing == -1:
            self.now_playing = 0
            return self[0]

        if self.loop == self.LOOP_ONE:
            return self[self.now_playing]

        self.now_playing += 1

        if self.loop == self.LOOP_ALL and self.now_playing >= len(self):
            self.now_playing = 0

        if self.now_playing >= len(self):
            self.now_playing = len(self) - 1
            return None

        return self[self.now_playing]