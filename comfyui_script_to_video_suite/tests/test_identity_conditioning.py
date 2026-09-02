from comfyui_script_to_video_suite.s2v_nodes.s2v_identity_conditioning_node import (
    CharacterIdentityConditioner_S2V,
    prompt_mentions_visible_identity,
)


def _result(**overrides):
    inputs = {
        "current_image": "current",
        "identity_image": "isaac-anchor",
        "context_images": "context",
        "detection_prompt": "Isaac runs toward the airlock.",
        "generation_prompt": "The camera follows him.",
        "identity_terms": "Isaac\nIssac\nIsaac Paulson",
        "identity_description": "young Ethiopian anime boy with black dreadlocks",
        "keep_visible": True,
    }
    inputs.update(overrides)
    return CharacterIdentityConditioner_S2V().condition(**inputs)["result"]


def test_identity_shot_uses_canonical_reference_and_locks_prompt():
    reference, prompt, active, status = _result()

    assert reference == "isaac-anchor"
    assert active is True
    assert "IDENTITY LOCK" in prompt
    assert "clearly visible throughout" in prompt
    assert "Identity active" in status


def test_non_identity_shot_keeps_context_without_prompt_rewrite():
    reference, prompt, active, status = _result(
        detection_prompt="The spacecraft crosses a blue nebula.",
        generation_prompt="The camera pulls back.",
    )

    assert reference == "context"
    assert prompt == "The camera pulls back."
    assert active is False
    assert "Identity inactive" in status


def test_offscreen_possession_does_not_activate_identity():
    assert not prompt_mentions_visible_identity("Isaac's ship enters orbit.", "Isaac")
    assert not prompt_mentions_visible_identity("Inside Isaac’s cabin, lights flicker.", "Isaac")
    assert prompt_mentions_visible_identity("Close-up of Isaac's face.", "Isaac")
    assert prompt_mentions_visible_identity("Issac turns toward camera.", "Isaac\nIssac")
