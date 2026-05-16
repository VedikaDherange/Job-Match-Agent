# Technical Writeup: Smart Job Match Agent

## Design Choices

When designing the Smart Job Match Agent, the primary directive was to balance intelligent, agentic behavior with strict production constraints—specifically, Vercel’s serverless environment, which imposes a 250MB limit and a strict timeout threshold. 

I chose **FastAPI** as the core framework because of its native support for asynchronous programming, Pydantic validation, and automatic OpenAPI documentation. Given that the agent relies heavily on external I/O (calling Google Gemini APIs), the async architecture allows the system to remain highly concurrent, avoiding blocking threads while waiting for LLM responses.

The architecture was intentionally kept modular, separating concerns into `services` (business and LLM logic), `utils` (math and data loading), and `api` (routing). This Clean Architecture approach ensures that if we later decide to swap Gemini for an open-source model or a different embedding provider, we only need to modify the respective service class rather than the core API handlers.

## Embedding Model Tradeoffs

A major architectural decision was whether to use local embeddings (e.g., `sentence-transformers/all-MiniLM-L6-v2`) or API-based embeddings. 

While `sentence-transformers` is excellent for zero-cost local execution, packaging it requires installing PyTorch. The PyTorch binaries alone far exceed Vercel's 250MB uncompressed limit for Serverless Functions. Furthermore, loading a local model into memory on every cold start in a serverless environment leads to unacceptable latency (often >10 seconds, triggering timeouts).

Consequently, I opted for **Google Gemini's `gemini-embedding-001`**. It provides superior semantic representation, supports high-dimensional similarity matching, and offloads the compute footprint entirely. Because it's on the generous Gemini Free Tier, it's highly economical and ensures the application remains perfectly lightweight for Vercel deployment. To bypass model availability limitations on the OpenAI-compatible layer, we interact with the Gemini REST API directly using `httpx`.

## Frontend Architecture

To provide a seamless demonstration of the agentic workflow, I built a highly responsive frontend using **React and Tailwind CSS v4**. It features a modern, glassmorphism aesthetic with micro-animations. It operates as a Single Page Application (SPA) that communicates directly with the FastAPI endpoints (`/recommend` and `/refine`). For Vercel deployment, it leverages a monorepo structure where the static frontend is served at the root and Python serverless functions handle the backend APIs.

## Agentic Architecture

The agentic system was designed using native Function Calling (Tools) rather than brittle prompt chaining. 

1. **Resume Parser Tool**: Instead of asking the LLM to output a JSON string and hoping the format is correct, we provide a strict JSON schema via the `tools` array. This guarantees that the LLM extracts `skills`, `experience_years`, and `preferred_roles` in a strongly typed format that our Pydantic models can ingest safely.
2. **Match Reasoning Tool**: The reasoning generation is also treated as a tool. The LLM is provided the candidate's profile and the exact context of the top matched jobs. It is instructed to use the tool to output an array of specific, personalized explanations. This prevents hallucination and keeps the reasoning grounded in the actual job descriptions and resume text.

## Failure Modes

1. **Gemini API Latency/Outages**: Because the core logic depends on Gemini, any degradation in their service directly impacts this API. 
2. **Malformed Resume Inputs**: If a user submits a completely nonsensical string, the semantic search will yield poor results. While the LLM parser handles missing data gracefully by inferring defaults, garbage-in inevitably means garbage-out.
3. **Cold Starts on Vercel**: Vercel free tier puts functions to sleep. The first request after a period of inactivity will incur a cold start penalty, compounded by the time required to precompute the `jobs.json` embeddings on the fly. 

## Scalability Challenges

Currently, the job dataset is loaded and embedded into memory at startup. This works well for 50 jobs, but it will fail entirely at scale (e.g., 50,000 jobs) due to memory constraints and startup time.

To scale this system, the in-memory array must be replaced with a dedicated Vector Database like Pinecone, Weaviate, or pgvector. A proper vector store would allow us to push the embeddings out of the application lifecycle entirely and perform sub-millisecond approximate nearest neighbor (ANN) searches.

## Honest Weaknesses

1. **TF-IDF/Keyword Fallback Missing**: The current system relies entirely on semantic search. Sometimes a candidate searches for a highly specific acronym that semantic models gloss over. A hybrid search (Vector + BM25 keyword matching) would yield much better results.
2. **Lack of Authentication**: The API is currently open. In production, an API gateway with rate limiting and JWT auth is required.
3. **In-Memory Caching**: The job dataset precomputation blocks the startup. On serverless, this means the first user pays the penalty for computing embeddings. 

## Future Improvements

1. **Hybrid Search**: Integrate a sparse retriever (BM25) alongside the dense vector embeddings, combining scores using Reciprocal Rank Fusion (RRF).
2. **Vector DB Integration**: Move `jobs.json` into a proper Vector database to enable filtering (e.g., semantic search *where* location = "Remote").
3. **Streaming Responses**: For the reasoning and clarifying question generation, use Server-Sent Events (SSE) to stream the text to the frontend, drastically reducing perceived latency.
4. **OpenTelemetry Logging**: Integrate structured observability to trace exactly how long the LLM calls take versus the embedding math.
