"""Offline system smoke tests for the assembled FR-1 through FR-5 MCP surface."""

import asyncio

import youtube_mcp.server as server_module
from youtube_mcp.providers.youtube import SearchVideo, VideoDetails

mcp = server_module.mcp


def test_mcp_registers_fr1_through_fr5_tools() -> None:
    """Verify the shared server assembles all discovery and playlist tools."""
    tools = asyncio.run(mcp.list_tools())

    names = {tool.name for tool in tools}
    assert {
        "find_similar_videos",  # FR-1
        "find_similar_channels",  # FR-2
        "recommend_videos",  # FR-3
        "analyze_engagement",  # FR-4
        "preview_playlist",  # FR-5 read-only preview
        "create_playlist_from_preview",  # FR-5 confirmation-gated write
    } <= names


def test_mcp_health_check_runs_without_youtube_or_database() -> None:
    """Exercise the assembled MCP call path without external services."""
    content, _ = asyncio.run(mcp.call_tool("health_check", {}))

    assert len(content) == 1
    assert "server is running" in content[0].text.casefold()


class _Reservation:
    def settle(self, actual) -> None:
        self.actual = actual


class _QuotaGate:
    def check_and_reserve(self, estimate):
        return _Reservation()


class _FakeAccountProvider:
    def list_liked_video_ids(self):
        return []

    def list_subscriptions(self):
        return []

    def list_playlist_items(self, playlist_id):
        return []

    def get_videos(self, video_ids):
        return {
            video_id: VideoDetails(
                video_id, None, "channel_01", "Teacher", None, 600, "Lesson 1", "en"
            )
            for video_id in video_ids
        }

    def get_category_names(self, category_ids):
        return {}

    def search_videos(self, topic, language_code):
        return [SearchVideo("video_00001", "Lesson 1", "Teacher")]

    def get_my_channel_id(self):
        return "channel_01"

    def create_playlist(self, title, visibility):
        return "playlist_00001"

    def add_video_to_playlist(self, playlist_id, video_id):
        return None


def _install_fake_account_services(monkeypatch) -> _FakeAccountProvider:
    provider = _FakeAccountProvider()
    monkeypatch.setattr(server_module, "_feature_quota_preflight", _QuotaGate())
    monkeypatch.setattr(server_module, "build_youtube_client", lambda **kwargs: object())
    monkeypatch.setattr(server_module, "YouTubeDataProvider", lambda client: provider)
    return provider


def test_fr4_engagement_tool_runs_through_mcp_with_fake_account(
    monkeypatch,
) -> None:
    """Exercise the FR-4 MCP tool boundary without OAuth or YouTube access."""
    _install_fake_account_services(monkeypatch)

    _, result = asyncio.run(
        mcp.call_tool(
            "analyze_engagement",
            {"start_date": "2026-01-01", "end_date": "2026-01-31"},
        )
    )

    assert result["analysis_period"]["video_count"] == 0
    assert result["comparison_period"] is None


def test_fr5_preview_and_confirmation_run_through_mcp_with_fake_account(
    monkeypatch,
) -> None:
    """Exercise FR-5 preview, decline, and confirmed fake write through MCP."""
    provider = _install_fake_account_services(monkeypatch)
    monkeypatch.setattr(server_module, "playlist_previews", server_module.PlaylistPreviewStore())

    _, preview = asyncio.run(
        mcp.call_tool(
            "preview_playlist",
            {
                "topic": "math",
                "total_duration_minutes": 20,
                "playlist_title": "Math lessons",
                "visibility": "private",
            },
        )
    )
    _, declined = asyncio.run(
        mcp.call_tool(
            "create_playlist_from_preview",
            {"preview_id": preview["preview_id"], "confirmed_by_user": False},
        )
    )

    assert preview["status"] == "preview"
    assert declined["status"] == "confirmation_required"
    assert declined["playlist_created"] is False

    _, created = asyncio.run(
        mcp.call_tool(
            "create_playlist_from_preview",
            {"preview_id": preview["preview_id"], "confirmed_by_user": True},
        )
    )

    assert created["status"] == "completed"
    assert created["playlist_url"].endswith("playlist_00001")
    assert created["added_video_ids"] == ["video_00001"]
    assert provider.get_my_channel_id() == "channel_01"
