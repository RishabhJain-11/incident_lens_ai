import base64
from pathlib import Path
from dataclasses import dataclass

@dataclass
class ParsedImage:
    extracted_text: str
    file_name: str
    
def encode_image(image_path: str) -> str:
    """Convert image to base64 for vision API."""
    with open(image_path, "rb") as f:
        return base64.b64decode(f.read()).decode("utf-8")
    
def parse_image(image_path: str, client) -> ParsedImage:
    """
    Uses Claude's vision to extract error text from a screenshot.
    client: anthropic.Anthropic() instance
    """
    
    base64_image = encode_image(image_path)
    ext = Path(image_path).suffix.lower()
    media_type_map = {
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".png": "image/png", ".gif": "image/gif", ".webp": "image/webp"
    }
    
    media_type = media_type_map.get(ext, "image/png")
    
    response = client.messages.create(
        model = "claude-sonnet-4-6",
        max_tokens = 1024,
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": media_type,
                        "data": base64_image
                    }
                },
                {
                    "type": "text",
                    "text": (
                        "This is a screenshot from a software incident. "
                        "Extract ALL visible text exactly as shown — error messages, "
                        "stack traces, status codes, component names, timestamps. "
                        "Do not summarize. Return only the extracted text."
                    )
                }
            ]
        }]
    )
    
    return ParsedImage(
        extracted_text=response.content[0].text,
        file_name=Path(image_path).name
    )