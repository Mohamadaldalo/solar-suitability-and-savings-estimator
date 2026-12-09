
import os

from huggingface_hub import InferenceClient


def generate_solar_preview(image_bytes: bytes) -> bytes:
    token = os.getenv("HF_TOKEN")

    if not token:
        raise RuntimeError("HF_TOKEN is not configured.")

    client = InferenceClient(
        provider="auto",
        api_key=token,
        timeout=120,
    )

    result = client.image_to_image(
        image=image_bytes,
        prompt=(
            "Photorealistically edit this property photograph by "
            "adding dark photovoltaic solar panels to the visible "
            "roof. Preserve the original building, roof geometry, "
            "camera perspective, lighting, and surroundings. "
            "Keep the result realistic. This is a visual concept, "
            "not a technical installation plan."
        ),
        model="black-forest-labs/FLUX.1-Kontext-dev",
    )

    from io import BytesIO

    output = BytesIO()
    result.save(output, format="PNG")
    return output.getvalue()
