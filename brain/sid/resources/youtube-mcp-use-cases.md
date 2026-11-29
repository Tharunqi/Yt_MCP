# Sid's YouTube Discovery — Use Cases

- **Scope:** Sid's FR-1 similar-video and FR-2 similar-channel tools only.
- **Requirements:** [[brain/sid/resources/youtube-mcp-requirements#FR-1|FR-1]], [[brain/sid/resources/youtube-mcp-requirements#FR-2|FR-2]]
- **Related views:** [[brain/sid/resources/youtube-mcp-uml]], [[brain/sid/resources/youtube-mcp-data-flow]]
- **Implementation:** `src/youtube_mcp/server.py`, `src/youtube_mcp/discovery/`
- **Reviewed:** 2026-11-28

These are Sid's discovery use cases, not a catalogue of every tool in the
project.

```mermaid
flowchart LR
    User[User]
    MCP[MCP client]
    System[Sid's YouTube Discovery tools]
    Video((Find similar videos — FR-1))
    Channel((Find similar channels — FR-2))
    Invalid((Handle invalid identifier clearly))
    API[(Public YouTube Data API)]
    Quota[(Quota preflight and ledger)]
    RankedVideos[Ranked videos with match reasons]
    RankedChannels[Ranked channels excluding input channel]
    Error[Clear resolution or validation error]

    User -->|video URL or ID| MCP
    User -->|channel URL, handle, or ID| MCP
    MCP --> System
    System --> Video
    System --> Channel
    System --> Invalid
    Video --> API
    Channel --> API
    Video --> Quota
    Channel --> Quota
    Video --> RankedVideos
    Channel --> RankedChannels
    Invalid --> Error
    RankedVideos --> MCP
    RankedChannels --> MCP
    Error --> MCP
    MCP --> User
```

FR-1 starts from one video identifier and returns ranked similar videos.
FR-2 starts from a channel URL, handle, or ID, samples that channel's recent
uploads, and returns ranked similar channels while excluding the input
channel. Both rely on public API data and quota accounting. See
[[brain/sid/resources/youtube-mcp-data-flow]] for their internal data paths.
