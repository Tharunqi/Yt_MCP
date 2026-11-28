# Sid's YouTube Discovery — UML View

- **Scope:** Sid's FR-1 similar-video and FR-2 similar-channel work, including their shared text-scoring refactor.
- **Requirements:** [[brain/sid/resources/youtube-mcp-requirements#FR-1|FR-1]], [[brain/sid/resources/youtube-mcp-requirements#FR-2|FR-2]]
- **Related views:** [[brain/sid/resources/youtube-mcp-data-flow]], [[brain/sid/resources/youtube-mcp-use-cases]]
- **Implementation:** `src/youtube_mcp/discovery/`, `src/youtube_mcp/common/text_similarity.py`, `src/youtube_mcp/providers/youtube.py`, and `src/youtube_mcp/quota/`
- **Reviewed:** 2026-11-28

This diagram shows only the classes and interfaces used by Sid's discovery
features. It omits other contributors' tools and project-wide workflows.

```mermaid
classDiagram
    direction LR

    class SimilarVideoProvider {
      <<protocol>>
      +get_video(identifier)
      +search_videos(query, max_results)
    }
    class SimilarChannelProvider {
      <<protocol>>
      +get_channel(identifier)
      +search_channels(query, max_results)
      +list_channel_uploads(channel, max_results)
    }
    class YouTubeProvider {
      +get_video(identifier)
      +search_videos(query, max_results)
      +get_channel(identifier)
      +search_channels(query, max_results)
      +list_channel_uploads(channel, max_results)
    }
    class VideoMetadata {
      +video_id: str
      +title: str
      +description: str
      +channel_id: str
      +tags: tuple
      +category_id: str
    }
    class ChannelMetadata {
      +channel_id: str
      +title: str
      +description: str
      +custom_url: str
      +uploads_playlist_id: str
    }
    class ChannelProfile {
      +channel: ChannelMetadata
      +uploads: tuple~VideoMetadata~
    }
    class RankedVideo {
      +video: VideoMetadata
      +score: float
      +reasons: tuple
    }
    class RankedChannel {
      +channel: ChannelMetadata
      +score: float
      +reasons: tuple
      +sampled_upload_count: int
    }
    class TextSimilarity {
      <<module>>
      +token_sequence(value)
      +token_set(value, stop_words)
      +ordered_tokens(value, stop_words)
      +ordered_overlap(left, right, overlap)
      +jaccard_similarity(left, right)
    }
    class QuotaPreflight {
      <<protocol>>
      +check_and_reserve(estimate)
    }
    class SQLAlchemyQuotaLedger {
      +check_and_reserve(estimate)
      +remaining_today()
    }

    YouTubeProvider ..|> SimilarVideoProvider
    YouTubeProvider ..|> SimilarChannelProvider
    YouTubeProvider ..> VideoMetadata : returns
    YouTubeProvider ..> ChannelMetadata : returns
    ChannelProfile *-- ChannelMetadata
    ChannelProfile o-- VideoMetadata
    RankedVideo --> VideoMetadata
    RankedChannel --> ChannelMetadata
    SimilarVideoProvider ..> TextSimilarity : FR-1 scoring
    SimilarChannelProvider ..> TextSimilarity : FR-2 scoring
    SQLAlchemyQuotaLedger ..|> QuotaPreflight
```

`TextSimilarity` contains shared normalization and overlap/Jaccard primitives;
each feature keeps its own query generation, stop words, and scoring weights.
See [[brain/sid/resources/youtube-mcp-data-flow]] for request paths.
