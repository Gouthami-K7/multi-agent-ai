import logging
import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("summarizer")

INPUT_FILE = "/data/ingested.txt"
OUTPUT_FILE = "/data/summary.txt"

OLLAMA_URL = "http://host.docker.internal:11434/api/generate"

SYSTEM_PROMPT = (
    "You are a helpful assistant that summarizes long text "
    "into key bullet points. Each bullet should be one "
    "concise sentence capturing a core insight."
)

def summarize(text):
    payload = {
        "model": "llama3",
        "prompt": f"{SYSTEM_PROMPT}\n\n{text[:8000]}",
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        response.raise_for_status()
        return response.json().get("response", "No response")
    except requests.exceptions.RequestException as e:
        logger.error(f"Ollama error: {e}")
        return f"Summarization failed: {e}"


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        raw_text = f.read()

    if not raw_text.strip():
        logger.warning("Empty input. Writing fallback summary.")
        summary = "No content to summarize."
    else:
        summary = summarize(raw_text)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(summary)

    logger.info(f"Summary written to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()