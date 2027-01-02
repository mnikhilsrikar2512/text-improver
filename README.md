# AI Text Improver API

[![CI](https://github.com/mnikhilsrikar2512/text-improver/actions/workflows/ci.yml/badge.svg)](https://github.com/mnikhilsrikar2512/text-improver/actions/workflows/ci.yml)

Turns a rough workplace message into clear, polite alternatives, using a language model on your own machine. No text leaves it and no API key is needed.

**Before:** `i cant come office tomorrow, have 2 meeting, pls tell Ravi`

**After:** `I won't be able to make it to the office tomorrow as I have two meetings scheduled. Could you please let Ravi know?`

Built with FastAPI, Ollama, Redis and LanguageTool.

![The page: a rough message on the left and three clearer versions on the right, with the numbers highlighted](docs/images/page.png)

## How a request is answered

1. **Check:** the message is checked for length and abusive language, and callers are rate limited.
2. **Cache:** if the same message was rewritten in the last hour, the saved answer is returned. Capitals, spacing, a missing apostrophe or a final full stop do not matter.
3. **Model:** otherwise the local model writes six rewrites in a fixed JSON shape. Any rewrite that adds, drops or changes a number is thrown away.
4. **Fallback:** if the model is unavailable, templates handle the phrases they know. Anything else comes back tidied, not guessed at.

Each answer says where it came from in `source`: `cache`, `model` or `fallback`.

Measured on an 8 GB M2 Mac with `llama3.2:3b`: about 10 to 25 seconds from the model and 2 ms from the cache.

### Why the cache does not match by meaning

Matching similar messages by embedding would give more cache hits, but it is unsafe for rewrites. With `nomic-embed-text`, these pairs score almost the same:

| Pair | Similarity |
| --- | --- |
| "could you send me the report" and "please send me the report" | 0.97 |
| "the meeting is **after** lunch" and "the meeting is **before** lunch" | 0.95 |

A cache that accepts the first pair is one small step from giving the second person the wrong message.

## Run it

You need Python 3.11 or later and [Ollama](https://ollama.com). Redis is optional, but without it there is no cache, rate limit or learning from feedback. LanguageTool needs Java, and grammar correction is skipped without it.

```bash
ollama pull llama3.2:3b
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

```bash
curl localhost:8000/improve-text -H "Content-Type: application/json" \
  -d '{"text": "i cant come office tomorrow, have 2 meeting, pls tell Ravi", "attempt": 0}'
```

Open http://127.0.0.1:8000 for the page, or http://127.0.0.1:8000/docs for the interactive API docs.

## Endpoints

| Endpoint | What it does |
| --- | --- |
| `GET /` | The page shown above. Copying a version or choosing "Not like this" also sends feedback. |
| `POST /improve-text` | Returns three rewrites. Raise `attempt` to get the next three. |
| `POST /feedback` | Records which suggestion was accepted or rejected, which shapes later answers for the same message. |
| `GET /metrics` | Requests, cache hit rate and average time for each source. |
| `GET /health`, `GET /ready` | Whether the API is up, and whether what it needs is reachable. |

## Settings

Set these as environment variables. The full list is in `app/config.py`.

| Variable | Default | Meaning |
| --- | --- | --- |
| `MODEL_NAME` | `llama3.2:3b` | Ollama model to use |
| `MODEL_TIMEOUT` | `60` | Seconds to wait for the model |
| `OLLAMA_URL` | `http://localhost:11434/api/generate` | Ollama address |
| `REDIS_HOST`, `REDIS_PORT` | `localhost`, `6379` | Redis address |
| `CACHE_TTL` | `3600` | Seconds an answer is kept |
| `RATE_LIMIT`, `RATE_WINDOW` | `30`, `60` | Requests allowed per window, in seconds |
| `REQUIRE_REDIS` | on in production | Refuse requests when Redis is down |
| `ALLOWED_ORIGINS` | `*` | Websites allowed to call the API |

Every request is written to `audit.log` with its IP address, time taken and a hash of the text, never the text itself. Change the location with `AUDIT_LOG_PATH`.

## Limits

- The model can still change the tone or a detail that is not a number. Read a suggestion before sending it.
- There is no login, so put the API behind one before exposing it.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests need no model, Redis or network.
