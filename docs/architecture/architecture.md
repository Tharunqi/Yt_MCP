# Architecture and Design

This design describes the current repository boundary and the target product
shape from the [SRS](../requirements/srs.md). Features marked planned are not
claimed as implemented. The implementation reference is [[brain/sid/projects/youtube-mcp-discovery]].

## Component view

```mermaid
flowchart LR
    User[Authorised user] <--> Browser[Local browser]
    Browser <--> UI[Loopback web UI]
    UI <-->|MCP Streamable HTTP| Server[FastMCP server]
    Host[Chatbot host and MCP client] <-->|MCP Streamable HTTP| Server
    Server --> Features[Feature services]
    Features --> Provider[YouTube provider interface]
    Provider <-->|HTTPS| API[YouTube Data API v3]
    Features --> Quota[Quota preflight and ledger]
    Quota --> DB[(PostgreSQL)]
    Server --> Auth[Google OAuth helper]
    Auth <-->|OAuth| Google[Google authorization]
    Skills[Host workflow skills] -. guide host workflow .-> Host
```

Feature code owns validation, ranking, analysis, and planning. API-specific
request construction and error conversion belong behind provider methods.
Skills describe orchestration and consent presentation; server code enforces
validation, quota, and confirmation. OAuth scopes are requested only for the
operation that needs them.

## Current runtime and module allocation

| Concern | Repository location | Status |
|---|---|---|
| MCP entry point and tool registration | `src/youtube_mcp/server.py` | Registered tools for FR-1 through FR-7 |
| Local browser UI and MCP client bridge | `src/youtube_mcp/ui.py`, `src/youtube_mcp/ui.html` | Separate Compose service; invokes the registered tools over Streamable HTTP |
| YouTube API adapters | `src/youtube_mcp/providers/youtube.py` | Shared provider classes |
| Public video and channel discovery | `src/youtube_mcp/discovery/similar_videos.py`, `src/youtube_mcp/discovery/similar_channels.py` | FR-1 and FR-2 implemented with bounded candidate pools |
| Engagement calculations | `src/youtube_mcp/engagement/` | FR-4 present |
| Playlist planning/preview/write | `src/youtube_mcp/playlists/` | FR-5 present |
| OAuth helpers | `src/youtube_mcp/auth/` | Used for private data and writes |
| Quota reservations | `src/youtube_mcp/quota/` | SQLAlchemy ledger; preflight for FR-1/2/3/4/5/6/7; bounded reads; playlist writes cost 50 units each |
| Personalized recommendations | `src/youtube_mcp/recommendations/`, `auth/`, `providers/`, `quota/` | FR-3 request-time workflow and deterministic duplicate/sparse/empty-pool handling merged in PRs #11 and #12 |
| Metadata summary | `src/youtube_mcp/summarization/` | FR-6 metadata-only MCP tool implemented |
| Playlist analysis | `src/youtube_mcp/analytics/playlist_analysis.py` | FR-7 present; bounded and request-scoped |

## FR-3 recommendation ranking

`recommend_videos` builds an in-memory profile from the request topic and the
authorized likes, subscriptions, and explicitly selected playlists. It searches
up to 25 topic candidates and may add up to five recent uploads from each of up
to five subscribed channels. Liked and selected-playlist video IDs are removed
from results. Duplicate IDs keep the representation with the highest score;
ties prefer more complete metadata and then a stable lexical order, so source
ordering does not change the result.

The base score is topic-token overlap (45%), creator affinity (25%), freshness
within 180 days (20%), and overlap with liked/saved metadata (10%). Missing
signals contribute zero. Selection then applies a diversity adjustment of 0.08
per already selected video from that channel (capped at 0.24) and returns at
most two results per channel. These weights and caps are explicit initial
heuristics for team review, not trained or globally optimal recommendation
weights. Each returned result includes its score, YouTube link, and reasons.
The profile is request-scoped and is not persisted.

## Video-to-playlist sequence

```mermaid
sequenceDiagram
    actor User
    participant Host as Chatbot host / skill
    participant MCP as MCP server
    participant API as YouTube Data API
    participant DB as Quota database
    User->>Host: Video + playlist constraints
    Host->>MCP: Read-only metadata summary (FR-6)
    MCP->>API: Fetch public metadata
    MCP-->>Host: Metadata-labelled summary
    Host->>MCP: Find similar videos (FR-1)
    MCP->>DB: Reserve quota before API calls
    MCP->>API: Bounded search and metadata fetch
    MCP-->>Host: Ranked candidates with reasons
    Host->>MCP: Preview constrained playlist (FR-5)
    MCP->>DB: Reserve search and metadata quota
    MCP->>API: Read-only candidate metadata
    MCP-->>Host: Preview title, items, duration, visibility
    Host-->>User: Present preview and ask for explicit confirmation
    User->>Host: Confirm or decline
    opt Explicit confirmation only
      Host->>MCP: Create from preview with confirmation
      MCP->>DB: Reserve channel check and playlist write quota
      MCP->>API: Create playlist and add items
      MCP-->>Host: Accurate full/partial write result
      Host->>MCP: Analyze playlist (FR-7)
      MCP->>API: Read playlist metadata
      MCP-->>Host: Descriptive metadata analysis
    end
```

FR-6 metadata summaries and FR-7 playlist analysis are implemented. The full
SK-1 host-to-tool end-to-end workflow still needs a product check.

## Quota data model (implemented records)

```mermaid
erDiagram
    QUOTA_BUCKET_USAGE {
      date quota_day PK
      string bucket_name PK
      int daily_limit
      int consumed
      int reserved
    }
    QUOTA_RESERVATION {
      string request_id PK
      date quota_day FK
      int estimated_default_bucket_units
      int estimated_search_query_calls
      int actual_default_bucket_units
      int actual_search_query_calls
      string status
      datetime created_at
      datetime settled_at
    }
    QUOTA_BUCKET_USAGE ||--o{ QUOTA_RESERVATION : "day and bucket accounting"
```

The SQLAlchemy schema currently defines daily bucket usage and per-request
reservations. The logical relation is enforced in reservation/settlement logic;
the model does not declare a direct relational foreign key. User preferences
and OAuth credentials are not represented in this current schema. Migrations
are deferred; `Base.metadata.create_all` only creates missing tables.

## Deployment and trust boundaries

Docker Compose runs the MCP app and PostgreSQL on a private compose network. The
MCP process listens on the container interface; Compose publishes port 8000 on
host loopback only (`127.0.0.1:8000`). A separate UI container connects to the
MCP endpoint over the Compose network; its browser port is also published on
host loopback only (`127.0.0.1:8081`). The UI uses a fixed allowlist of MCP tool
names and submits JSON arguments to its same-origin local bridge. YouTube and
Google OAuth are external HTTPS boundaries. API responses are untrusted data.
Secrets are supplied through the runtime environment or protected local OAuth
files, never embedded in source, images, Brain notes, fixtures, or logs. Remote
deployment needs a separate authentication, TLS, and Origin/host review.

Open design decisions are recorded in the [SRS](../requirements/srs.md) and
[development plan](../development-plan.md).
