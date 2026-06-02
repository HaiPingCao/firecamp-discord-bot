import asyncio
import json
import os
import time
from dataclasses import dataclass
from collections.abc import AsyncGenerator
# from typing import Optional

import websockets
from websockets.exceptions import ConnectionClosed

from utils.parser import link_parser, link_type


Track = list


@dataclass
class MusicApiHealth:
    ok: bool
    error: str | None
    latency_ms: float | None


@dataclass
class ResolvedRequest:
    source_type: str
    url: str
    start_index: int | None
    end_index: int | None


class MusicApiClient:
    def __init__(
        self,
        ws_url: str | None = None,
        health_timeout: int = 3,
    ):
        self.ws_url = ws_url or os.getenv(
            "MUSIC_API_WS_URL",
            "ws://localhost:8000/ws/music",
        )
        self.health_timeout = health_timeout

    async def health_check(self) -> MusicApiHealth:
        start = time.monotonic()

        try:
            ws = await asyncio.wait_for(
                websockets.connect(self.ws_url),
                timeout=self.health_timeout,
            )
            await ws.close()

            return MusicApiHealth(
                ok=True,
                latency_ms=(time.monotonic() - start) * 1000,
                error=None,
            )

        except asyncio.TimeoutError:
            return MusicApiHealth(ok=False, error="Music API health check timed out.", latency_ms=None)

        except ConnectionRefusedError:
            return MusicApiHealth(
                ok=False,
                error="Music API connection refused. Is the server running?",
                latency_ms=None,
            )

        except OSError as e:
            return MusicApiHealth(ok=False, error=f"Could not connect to music API: {e}", latency_ms=None)

        except Exception as e:
            return MusicApiHealth(ok=False, error=f"Music API health check failed: {e}", latency_ms=None)

    def resolve_request(
        self,
        url: str,
        start_index: int | None,
        end_index: int | None,
    ) -> ResolvedRequest:
        parsed = link_parser(url)
        source_type = link_type(parsed)

        if source_type == "NL":
            raise ValueError("Not a valid YouTube link.")

        if start_index is not None and start_index < 1:
            raise ValueError("start_index must be 1 or higher.")

        if end_index is not None and end_index < 1:
            raise ValueError("end_index must be 1 or higher.")

        if start_index is not None and end_index is not None and end_index < start_index:
            raise ValueError("end_index must be greater than or equal to start_index.")

        if source_type == "RD":
            if start_index is not None and start_index > 20:
                raise ValueError("Radio playlist is capped at index 20.")
            end_index = min(end_index, 20) if end_index is not None else 20

        return ResolvedRequest(
            source_type=source_type,
            url=url,
            start_index=start_index,
            end_index=end_index,
        )

    def build_payload(
        self,
        url: str,
        start_index: int | None,
        end_index: int | None,
    ) -> dict:
        payload: dict = {"url": url}

        if start_index is not None:
            payload["start_index"] = start_index

        if end_index is not None:
            payload["end_index"] = end_index

        return payload

    @staticmethod
    def normalize_track(raw_track) -> Track | None:
        if not isinstance(raw_track, (list, tuple)) or len(raw_track) < 5:
            return None

        title, youtube_url, duration, sound_url, thumbnail = raw_track[:5]

        if not title or not youtube_url or not sound_url:
            return None

        return [title, youtube_url, duration, sound_url, thumbnail]

    async def stream_tracks(
        self,
        url: str,
        start_index: int | None = None,
        end_index: int | None = None,
    ) -> AsyncGenerator[Track, None]:
        payload = self.build_payload(url, start_index, end_index)

        try:
            async with websockets.connect(self.ws_url) as ws:
                await ws.send(json.dumps(payload))

                while True:
                    try:
                        message = await ws.recv()
                    except ConnectionClosed:
                        break

                    try:
                        data = json.loads(message)
                    except json.JSONDecodeError:
                        print(f"Invalid WebSocket JSON response: {message}")
                        continue

                    if data.get("status") == "complete":
                        break

                    if data.get("success") is False:
                        error = data.get("error") or "Unknown music API error"
                        print(f"Music API segment failed: {error}")
                        continue

                    for raw_track in data.get("tracks", []):
                        track = self.normalize_track(raw_track)

                        if track is None:
                            print(f"Invalid track format received: {raw_track}")
                            continue

                        yield track

        except ConnectionRefusedError:
            raise RuntimeError("Music API connection refused. Is the server running?")

        except OSError as e:
            raise RuntimeError(f"Could not connect to music API: {e}")

        except Exception as e:
            raise RuntimeError(f"Music API error: {e}")

    async def fetch_first_track(
        self,
        url: str,
        start_index: int | None,
        end_index: int | None,
    ):
        stream = self.stream_tracks(url, start_index, end_index)

        try:
            first_track = await anext(stream)
            return first_track, stream

        except StopAsyncIteration:
            return None, stream

        except Exception:
            await stream.aclose()
            raise
