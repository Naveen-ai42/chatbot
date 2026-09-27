# Atlas Knowledge Assistant

A general-purpose, retrieval-augmented Python assistant. It searches a local knowledge library across subjects, shows which sources informed each answer, and can optionally use an OpenAI-compatible model to write a natural-language answer grounded in retrieved passages. It runs on the Python standard library and needs no package installation.

## Run it

```powershell
python main.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Stop the server with `Ctrl+C`.

Create an account from the login page; each user chooses a unique username and a password of at least 5 characters. Longer, unique passwords are strongly recommended. Passwords are stored as salted scrypt hashes in `.atlas_auth.json`, and browsers receive HTTP-only, same-site session cookies that expire after eight hours. Sign out from the top-right of the chat. Accounts share this local knowledge workspace. This is intended for local development only; do not expose this standard-library HTTP server to the public internet or use it as production authentication.

Without an API key, the assistant ranks relevant passages locally with BM25 and returns matching notes with citations. Add or edit Markdown (`.md`) and plain text (`.txt`) files in `knowledge/`; the library is re-read for each question. You can also use **Add sources** in the app to add files without restarting the server. Individual uploads are limited to 350 KB.

To enable generative answers grounded in retrieved passages, set an OpenAI API key in PowerShell before starting the server:

```powershell
$env:OPENAI_API_KEY = "your-api-key"
python main.py
```

Optional settings are `OPENAI_MODEL` (defaults to `gpt-4o-mini`), `OPENAI_BASE_URL` (defaults to `https://api.openai.com/v1`), `CHATBOT_HOST` (defaults to `127.0.0.1`), and `CHATBOT_PORT` (defaults to `8000`). The model key stays on the Python server and is never sent to the browser. If the model endpoint is unavailable, the assistant falls back to local retrieval and displays the source passages.

Atlas also handles basic conversation locally and provides a human-support handoff response. In PowerShell, set `$env:SUPPORT_EMAIL = "help@yourcompany.com"` before starting the server to show a clickable email handoff. Without it, the assistant clearly says that a live-agent system is not connected. This starter does not include a staffed live-chat inbox.

The starter library covers science and nature, digital literacy, health and wellbeing, personal finance, learning and work, travel and geography, home and environment, and everyday math. This sample educational content is not professional advice. Keep your knowledge files accurate, current, and appropriate for your users. For very large collections or semantic matching of paraphrases, the next step would be adding embeddings and a vector database; this starter uses lightweight lexical BM25 retrieval so it runs locally without extra services.

## Test

```powershell
python -m unittest discover -s tests -v
```
