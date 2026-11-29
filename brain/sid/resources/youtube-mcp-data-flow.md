# Sid's YouTube Discovery — Data Flow

- **Scope:** Sid's FR-1 similar-video and FR-2 similar-channel requests.
- **Requirements:** [[brain/sid/resources/youtube-mcp-requirements#FR-1|FR-1]], [[brain/sid/resources/youtube-mcp-requirements#FR-2|FR-2]]
- **Related views:** [[brain/sid/resources/youtube-mcp-uml]], [[brain/sid/resources/youtube-mcp-use-cases]]
- **Implementation:** `src/youtube_mcp/discovery/`, `src/youtube_mcp/providers/youtube.py`, `src/youtube_mcp/common/text_similarity.py`, `src/youtube_mcp/quota/`
- **Reviewed:** 2026-11-28

This view covers only the two discovery tools owned by Sid. A video identifier
and a channel identifier enter separate flows. Each flow retrieves public data,
builds candidates, scores them, and returns a ranked list. Quota preflight is
part of these discovery requests.

```mermaid
flowchart LR
    User[User]
    Client[MCP client]
    Server[Discovery MCP server]
    Validate[Validate and resolve identifier]
    Video[FR-1 similar videos]
    Channel[FR-2 similar channels]
    Provider[YouTubeProvider]
    API[YouTube Data API v3]
    Profile[Build bounded channel profile]
    Candidate[Build bounded candidate pool]
    Score[Feature-specific query and scoring logic]
    Shared[Shared tokenization, overlap, and Jaccard functions]
    Quota[Quota preflight and accounting]
    Ledger[(SQLAlchemy quota ledger)]
    Results[Ranked results with explanations]

    User -->|video URL or ID| Client
    User -->|channel URL, handle, or ID| Client
    Client -->|MCP tool request| Server
    Server --> Validate
    Validate --> Video
    Validate --> Channel
    Video --> Quota
    Channel --> Quota
    Quota --> Ledger
    Video --> Provider
    Channel --> Provider
    Provider <-->|public video/channel metadata, searches, upload samples| API
    Provider --> Candidate
    Provider --> Profile
    Profile --> Candidate
    Candidate --> Score
    Score --> Shared
    Shared --> Results
    Results --> Client
    Client --> User
```

FR-1 resolves a seed video and searches for related video candidates. FR-2
resolves the supplied channel itself, samples recent uploads, and uses that
channel-level profile to search and rank candidate channels. Neither flow
uses a user's private YouTube account data. See [[brain/sid/resources/youtube-mcp-use-cases]].
