def describe_image(image_bytes: bytes, mime: str, prompt: str, detail: str) -> str:
    """Abhi nakli jawab. Asli model (Ollama) isi function mein jodenge."""
    kb = len(image_bytes) // 1024
    return (
        f"[Demo answer] I received a {mime} image ({kb} KB). "
        f"Your request was: \"{prompt}\" (detail level: {detail}). "
        "A real vision model will be connected here."
    )
