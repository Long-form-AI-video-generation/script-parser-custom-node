import re


DEFAULT_IDENTITY_TERMS = "Isaac\nIssac\nIsaac Paulson"

DEFAULT_IDENTITY_DESCRIPTION = (
    "a young Ethiopian anime boy with warm medium-dark brown skin, a slim lanky "
    "build, expressive dark brown eyes, medium-length black freeform dreadlocks, "
    "a cream V-neck shirt with Ethiopian-inspired geometric trim, dark gray pants, "
    "and simple black shoes"
)

NON_VISIBLE_POSSESSIONS = {
    "cabin",
    "helmet",
    "log",
    "message",
    "quarters",
    "recording",
    "room",
    "ship",
    "shuttle",
    "spacecraft",
    "voice",
    "weapon",
}


def _identity_terms(value):
    return [
        term.strip()
        for term in re.split(r"[,\n]", str(value or ""))
        if term.strip()
    ]


def prompt_mentions_visible_identity(prompt, identity_terms):
    """Match a named character while rejecting obvious off-screen possessions."""
    text = str(prompt or "")
    for term in _identity_terms(identity_terms):
        matches = list(
            re.finditer(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text, re.IGNORECASE)
        )
        for match in matches:
            following = text[match.end():]
            possession = re.match(r"\s*[\'\u2019]s\s+([A-Za-z-]+)", following)
            if possession and possession.group(1).lower() in NON_VISIBLE_POSSESSIONS:
                continue
            return True
    return False


class CharacterIdentityConditioner_S2V:
    """Use one canonical character image whenever the current shot shows that character."""

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("NaN")

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "current_image": ("IMAGE",),
                "identity_image": ("IMAGE",),
                "detection_prompt": ("STRING", {"forceInput": True}),
                "generation_prompt": ("STRING", {"forceInput": True}),
                "identity_terms": (
                    "STRING",
                    {
                        "default": DEFAULT_IDENTITY_TERMS,
                        "multiline": True,
                        "tooltip": "Character names or aliases, separated by commas or new lines.",
                    },
                ),
                "identity_description": (
                    "STRING",
                    {
                        "default": DEFAULT_IDENTITY_DESCRIPTION,
                        "multiline": True,
                        "tooltip": "Canonical visible traits reinforced in matching video prompts.",
                    },
                ),
                "keep_visible": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "context_images": ("IMAGE",),
            },
        }

    RETURN_TYPES = ("IMAGE", "STRING", "BOOLEAN", "STRING")
    RETURN_NAMES = (
        "reference_images",
        "conditioned_prompt",
        "identity_active",
        "status",
    )
    FUNCTION = "condition"
    CATEGORY = "Script To Video Suite/Consistency"

    def condition(
        self,
        current_image,
        identity_image,
        detection_prompt,
        generation_prompt,
        identity_terms=DEFAULT_IDENTITY_TERMS,
        identity_description=DEFAULT_IDENTITY_DESCRIPTION,
        keep_visible=True,
        context_images=None,
    ):
        active = prompt_mentions_visible_identity(detection_prompt, identity_terms)
        generation_prompt = " ".join(str(generation_prompt or "").split())
        terms = _identity_terms(identity_terms)
        primary_name = terms[0] if terms else "character"

        if active:
            visibility = (
                " Keep the character clearly visible throughout the complete shot."
                if keep_visible
                else ""
            )
            identity_lock = (
                f"IDENTITY LOCK: Preserve exactly the same {primary_name} shown in the identity "
                f"reference: {str(identity_description or '').strip()}. Preserve the same face, "
                "skin tone, age, hairstyle, body proportions, outfit, and 2D anime rendering. "
                f"Never replace {primary_name} with another person.{visibility}"
            )
            conditioned_prompt = f"{identity_lock} {generation_prompt}".strip()
            reference_images = identity_image
            status = f"Identity active: retaining canonical {primary_name} reference."
        else:
            conditioned_prompt = generation_prompt
            reference_images = context_images if context_images is not None else current_image
            status = f"Identity inactive: {primary_name} is not visibly present; using shot context."

        print(f"Character Identity Conditioner: {status}", flush=True)
        return {
            "ui": {"text": [status]},
            "result": (reference_images, conditioned_prompt, active, status),
        }
