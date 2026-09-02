#!/usr/bin/env python3
import copy
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "workflows" / "aug_11_isaac_identity_metrics.json"
TARGET = ROOT / "workflows" / "aug_11_isaac_identity_memory_test.json"

OUTPUT_ROOT = "aug_11_isaac_identity_memory_test"
FILE_SUFFIX = "test"
IDENTITY_TERMS = "Isaac\nIssac\nIsaac Paulson"
IDENTITY_DESCRIPTION = (
    "A young Ethiopian anime boy with warm medium-dark brown skin, a slim lanky build, "
    "expressive dark brown eyes, and medium-length black freeform dreadlocks that fan "
    "outward in a slightly messy style. He wears a loose cream V-neck T-shirt with "
    "traditional Ethiopian-inspired geometric trim on the collar and sleeves, dark gray "
    "straight-leg pants, and simple black shoes."
)
IDENTITY_PROMPT = (
    "POLISHED FULL-COLOR HAND-PAINTED JAPANESE FANTASY ANIMATION FRAME, #issac, Isaac, "
    "single-character identity reference, centered medium full shot, facing camera, neutral "
    "expression, clearly visible face and complete hairstyle, clean stable silhouette, "
    "consistent costume reference, a young Ethiopian anime boy with warm medium-dark brown "
    "skin, a slim lanky build, expressive dark brown eyes, medium-length black freeform "
    "dreadlocks that fan outward in a slightly messy style, loose cream V-neck T-shirt with "
    "traditional Ethiopian-inspired geometric trim on the collar and sleeves, dark gray "
    "straight-leg pants, simple black shoes, softly lit spacecraft interior, finished 2D "
    "anime cel painting, no other people"
)


def node_map(workflow):
    return {node["id"]: node for node in workflow["nodes"]}


def disconnect(workflow, link_id):
    nodes = node_map(workflow)
    found = next((link for link in workflow["links"] if link[0] == link_id), None)
    if found is None:
        return
    _, origin_id, origin_slot, target_id, target_slot, _ = found
    output_links = nodes[origin_id]["outputs"][origin_slot].get("links") or []
    nodes[origin_id]["outputs"][origin_slot]["links"] = [
        value for value in output_links if value != link_id
    ] or None
    if nodes[target_id]["inputs"][target_slot].get("link") == link_id:
        nodes[target_id]["inputs"][target_slot]["link"] = None
    workflow["links"] = [link for link in workflow["links"] if link[0] != link_id]


def remove_node(workflow, node_id):
    connected = [
        link[0]
        for link in workflow["links"]
        if link[1] == node_id or link[3] == node_id
    ]
    for link_id in connected:
        disconnect(workflow, link_id)
    workflow["nodes"] = [node for node in workflow["nodes"] if node["id"] != node_id]


def clear_links(node):
    for node_input in node.get("inputs", []):
        node_input["link"] = None
    for output in node.get("outputs", []):
        output["links"] = None


def clone_node(workflow, source_id, new_id, position, title, collapsed=True):
    source = node_map(workflow)[source_id]
    node = copy.deepcopy(source)
    node["id"] = new_id
    node["pos"] = list(position)
    node["title"] = title
    node["order"] = max(item.get("order", 0) for item in workflow["nodes"]) + 1
    node["flags"] = {"collapsed": collapsed} if collapsed else {}
    clear_links(node)
    workflow["nodes"].append(node)
    return node


def add_link(workflow, origin_id, origin_slot, target_id, target_slot, link_type):
    nodes = node_map(workflow)
    target = nodes[target_id]["inputs"][target_slot]
    if target.get("link") is not None:
        disconnect(workflow, target["link"])

    workflow["last_link_id"] += 1
    link_id = workflow["last_link_id"]
    workflow["links"].append(
        [link_id, origin_id, origin_slot, target_id, target_slot, link_type]
    )
    target["link"] = link_id
    output = nodes[origin_id]["outputs"][origin_slot]
    output.setdefault("links", None)
    output["links"] = (output["links"] or []) + [link_id]
    return link_id


def primitive_string_node(node_id, position):
    return {
        "id": node_id,
        "type": "PrimitiveStringMultiline",
        "pos": list(position),
        "size": [610, 330],
        "flags": {},
        "order": 0,
        "mode": 0,
        "inputs": [
            {
                "name": "value",
                "type": "STRING",
                "widget": {"name": "value"},
                "link": None,
            }
        ],
        "outputs": [{"name": "STRING", "type": "STRING", "links": None}],
        "title": "EDITABLE CANONICAL ISAAC T2V IDENTITY PROMPT",
        "properties": {
            "cnr_id": "comfy-core",
            "ver": "0.5.0",
            "Node name for S&R": "PrimitiveStringMultiline",
            "widget_ue_connectable": {},
        },
        "widgets_values": [IDENTITY_PROMPT],
        "color": "#24464a",
        "bgcolor": "#35686d",
    }


def identity_conditioner_node(node_id, position, title, color, bgcolor):
    return {
        "id": node_id,
        "type": "CharacterIdentityConditioner_S2V",
        "pos": list(position),
        "size": [510, 270],
        "flags": {},
        "order": 0,
        "mode": 0,
        "inputs": [
            {"name": "current_image", "type": "IMAGE", "link": None},
            {"name": "identity_image", "type": "IMAGE", "link": None},
            {"name": "detection_prompt", "type": "STRING", "link": None},
            {"name": "generation_prompt", "type": "STRING", "link": None},
            {"name": "context_images", "shape": 7, "type": "IMAGE", "link": None},
        ],
        "outputs": [
            {"name": "reference_images", "type": "IMAGE", "links": None},
            {"name": "conditioned_prompt", "type": "STRING", "links": None},
            {"name": "identity_active", "type": "BOOLEAN", "links": None},
            {"name": "status", "type": "STRING", "links": None},
        ],
        "title": title,
        "properties": {
            "aux_id": "Long-form-AI-video-generation/script-parser-custom-node",
            "Node name for S&R": "CharacterIdentityConditioner_S2V",
            "widget_ue_connectable": {},
        },
        "widgets_values": [IDENTITY_TERMS, IDENTITY_DESCRIPTION, True],
        "color": color,
        "bgcolor": bgcolor,
    }


def note_node(node_id, position):
    return {
        "id": node_id,
        "type": "Note",
        "pos": list(position),
        "size": [610, 180],
        "flags": {},
        "order": 0,
        "mode": 0,
        "inputs": [],
        "outputs": [],
        "properties": {"widget_ue_connectable": {}},
        "widgets_values": [
            "This dedicated T2V pass creates one canonical Isaac reference before the "
            "storyboard videos run. Check the preview. Every shot whose image prompt visibly "
            "mentions Isaac receives this same reference plus an identity-lock motion prompt. "
            "Other shots continue using semantic context frames."
        ],
        "color": "#24464a",
        "bgcolor": "#35686d",
    }


def validate_graph(workflow):
    nodes = node_map(workflow)
    if len(nodes) != len(workflow["nodes"]):
        raise ValueError("Workflow contains duplicate node IDs.")
    links = {link[0]: link for link in workflow["links"]}
    if len(links) != len(workflow["links"]):
        raise ValueError("Workflow contains duplicate link IDs.")

    for link_id, origin_id, origin_slot, target_id, target_slot, _ in workflow["links"]:
        if origin_id not in nodes or target_id not in nodes:
            raise ValueError(f"Link {link_id} references a missing node.")
        if link_id not in (nodes[origin_id]["outputs"][origin_slot].get("links") or []):
            raise ValueError(f"Link {link_id} is missing from its origin output.")
        if nodes[target_id]["inputs"][target_slot].get("link") != link_id:
            raise ValueError(f"Link {link_id} is missing from its target input.")

    for node in workflow["nodes"]:
        for node_input in node.get("inputs", []):
            if node_input.get("link") is not None and node_input["link"] not in links:
                raise ValueError(f"Node {node['id']} has a dangling input link.")
        for output in node.get("outputs", []):
            for link_id in output.get("links") or []:
                if link_id not in links:
                    raise ValueError(f"Node {node['id']} has a dangling output link.")


def build():
    workflow = json.loads(SOURCE.read_text(encoding="utf-8"))
    workflow["id"] = "4e187941-0b8e-4e42-aed0-11aac1d0f3ab"

    # Replace the old first-storyboard-frame anchor and its diluted batching chain.
    for node_id in (211, 248):
        remove_node(workflow, node_id)
    for link_id in (301, 308, 321, 328, 336, 345, 346, 348):
        disconnect(workflow, link_id)

    nodes = node_map(workflow)
    nodes[182]["widgets_values"][0] = "character_bible.json"
    nodes[237]["widgets_values"] = [OUTPUT_ROOT, FILE_SUFFIX]
    nodes[252]["widgets_values"][0] = OUTPUT_ROOT
    nodes[252]["widgets_values"][1] = "generation_metrics_test"
    for node_id, relative_prefix in {
        36: "final/video_test",
        57: "seed/seed_test",
        77: "sections/first_test",
        163: "sections/loop_test",
    }.items():
        values = nodes[node_id]["widgets_values"]
        values["filename_prefix"] = f"{OUTPUT_ROOT}/{relative_prefix}"

    nodes[36]["title"] = "ACTIVE TEST - Save Final Stitched 16 FPS MP4"
    nodes[74]["title"] = "PREVIEW - First Storyboard T2V Keyframe"
    nodes[69]["title"] = "First I2V CLIP - storyboard start + conditional Isaac memory"
    nodes[69]["widgets_values"][1] = 0.65
    nodes[156]["title"] = "Loop I2V CLIP - routed start + conditional Isaac memory/context"
    nodes[156]["widgets_values"][1] = 0.65

    nodes[246]["title"] = "Set_CanonicalIsaacAnchor (dedicated T2V portrait)"
    nodes[246]["widgets_values"] = ["IsaacIdentityAnchor"]
    nodes[246]["pos"] = [10170, -1010]
    nodes[247]["title"] = "Get_CanonicalIsaacAnchor_for_Loop"
    nodes[247]["widgets_values"] = ["IsaacIdentityAnchor"]
    nodes[247]["pos"] = [5520, 1120]
    nodes[253]["title"] = "Get_CanonicalIsaacAnchor_for_Metrics"
    nodes[253]["widgets_values"] = ["IsaacIdentityAnchor"]

    # Dedicated canonical Isaac image generation branch.
    workflow["nodes"].append(primitive_string_node(256, [7000, -1510]))
    anchor_lora = clone_node(
        workflow, 212, 257, [7650, -1510], "Isaac T2V LoRA from Character Bible", False
    )
    anchor_lora["color"], anchor_lora["bgcolor"] = "#24464a", "#35686d"
    anchor_lora["widgets_values"] = [
        "# Managed by character_bible.json via lora_map_override.",
        "exact",
    ]
    anchor_merge = clone_node(
        workflow, 225, 258, [8060, -1510], "Merge Isaac + T2V Distillation LoRAs", True
    )
    anchor_merge["color"], anchor_merge["bgcolor"] = "#24464a", "#35686d"
    anchor_set_lora = clone_node(
        workflow, 213, 259, [8380, -1510], "Apply Isaac LoRA to Canonical T2V Pass", True
    )
    anchor_set_lora["color"], anchor_set_lora["bgcolor"] = "#24464a", "#35686d"
    anchor_encode = clone_node(
        workflow, 55, 260, [8700, -1510], "Encode Canonical Isaac Identity Prompt", True
    )
    anchor_encode["color"], anchor_encode["bgcolor"] = "#24464a", "#35686d"
    anchor_empty = clone_node(
        workflow, 51, 261, [9080, -1510], "Canonical 1-Frame T2V Latent", True
    )
    anchor_empty["color"], anchor_empty["bgcolor"] = "#24464a", "#35686d"
    anchor_sampler = clone_node(
        workflow, 102, 262, [9320, -1510], "Generate Canonical Isaac T2V Frame - 4 Steps", True
    )
    anchor_sampler["color"], anchor_sampler["bgcolor"] = "#24464a", "#35686d"
    anchor_cleanup = clone_node(
        workflow, 186, 263, [9570, -1510], "GPU Cleanup - Canonical Isaac T2V", True
    )
    anchor_cleanup["widgets_values"][0] = "After canonical Isaac T2V sampler"
    anchor_decode = clone_node(
        workflow, 52, 264, [9820, -1510], "Decode Canonical Isaac Frame", True
    )
    anchor_decode["color"], anchor_decode["bgcolor"] = "#24464a", "#35686d"
    anchor_frame = clone_node(
        workflow, 59, 265, [10070, -1510], "Use Canonical Isaac Frame 0", True
    )
    anchor_frame["color"], anchor_frame["bgcolor"] = "#24464a", "#35686d"
    anchor_resize = clone_node(
        workflow, 154, 266, [10070, -1370], "Resize Canonical Isaac for Wan I2V", True
    )
    anchor_resize["color"], anchor_resize["bgcolor"] = "#24464a", "#35686d"
    anchor_preview = clone_node(
        workflow, 74, 267, [10420, -1510], "PREVIEW - Canonical Isaac Identity Anchor", False
    )
    anchor_preview["size"] = [520, 420]
    anchor_preview["color"], anchor_preview["bgcolor"] = "#24464a", "#35686d"

    first_anchor_get = clone_node(
        workflow, 247, 268, [4200, -410], "Get_CanonicalIsaacAnchor_for_First_Section", True
    )
    first_anchor_get["widgets_values"] = ["IsaacIdentityAnchor"]
    first_conditioner = identity_conditioner_node(
        269,
        [4460, -430],
        "Conditional Isaac Memory - First I2V Section",
        "#26324d",
        "#3a4c73",
    )
    loop_conditioner = identity_conditioner_node(
        270,
        [5780, 1110],
        "Conditional Isaac Memory - Current Loop Section",
        "#4a3424",
        "#6b4b33",
    )
    loop_preview = clone_node(
        workflow, 74, 271, [5350, 1460], "PREVIEW - Current Per-Shot T2V Keyframe", False
    )
    loop_preview["size"] = [390, 310]
    loop_preview["color"], loop_preview["bgcolor"] = "#4a3424", "#6b4b33"
    workflow["nodes"].extend([first_conditioner, loop_conditioner, note_node(272, [7000, -1120])])

    identity_model_get = clone_node(
        workflow, 138, 273, [8380, -1380], "Get_T2VModel_for_Canonical_Identity", True
    )
    identity_t5_get = clone_node(
        workflow, 135, 274, [8700, -1380], "Get_WanT5_for_Canonical_Identity", True
    )
    identity_vae_get = clone_node(
        workflow, 136, 275, [9820, -1380], "Get_WanVAE_for_Canonical_Identity", True
    )
    for node in (identity_model_get, identity_t5_get, identity_vae_get):
        node["color"], node["bgcolor"] = "#24464a", "#35686d"

    # Canonical T2V branch links.
    add_link(workflow, 256, 0, 257, 0, "STRING")
    add_link(workflow, 218, 0, 257, 1, "WANVIDLORA")
    add_link(workflow, 182, 3, 257, 2, "STRING")
    add_link(workflow, 257, 0, 258, 0, "WANVIDLORA")
    add_link(workflow, 180, 0, 258, 1, "WANVIDLORA")
    add_link(workflow, 273, 0, 259, 0, "WANVIDEOMODEL")
    add_link(workflow, 258, 0, 259, 1, "WANVIDLORA")
    add_link(workflow, 274, 0, 260, 0, "WANTEXTENCODER")
    add_link(workflow, 257, 2, 260, 2, "STRING")
    add_link(workflow, 259, 0, 262, 0, "WANVIDEOMODEL")
    add_link(workflow, 261, 0, 262, 1, "WANVIDIMAGE_EMBEDS")
    add_link(workflow, 260, 0, 262, 2, "WANVIDEOTEXTEMBEDS")
    add_link(workflow, 262, 0, 263, 0, "LATENT")
    add_link(workflow, 275, 0, 264, 0, "WANVAE")
    add_link(workflow, 263, 0, 264, 1, "LATENT")
    add_link(workflow, 264, 0, 265, 0, "IMAGE")
    add_link(workflow, 265, 0, 266, 0, "IMAGE")
    add_link(workflow, 266, 0, 246, 0, "IMAGE")
    add_link(workflow, 266, 0, 267, 0, "IMAGE")

    # First section: exact storyboard keyframe + canonical Isaac when Isaac is visible.
    add_link(workflow, 154, 0, 269, 0, "IMAGE")
    add_link(workflow, 268, 0, 269, 1, "IMAGE")
    add_link(workflow, 222, 0, 269, 2, "STRING")
    add_link(workflow, 222, 1, 269, 3, "STRING")
    add_link(workflow, 269, 0, 69, 2, "IMAGE")
    add_link(workflow, 269, 1, 66, 2, "STRING")
    add_link(workflow, 269, 1, 226, 0, "STRING")

    # Loop sections: preserve Isaac with the fixed anchor; otherwise preserve semantic context.
    add_link(workflow, 210, 0, 270, 0, "IMAGE")
    add_link(workflow, 247, 0, 270, 1, "IMAGE")
    add_link(workflow, 229, 0, 270, 2, "STRING")
    add_link(workflow, 229, 1, 270, 3, "STRING")
    add_link(workflow, 236, 0, 270, 4, "IMAGE")
    add_link(workflow, 270, 0, 156, 2, "IMAGE")
    add_link(workflow, 270, 1, 167, 2, "STRING")
    add_link(workflow, 270, 1, 233, 0, "STRING")
    add_link(workflow, 209, 0, 271, 0, "IMAGE")

    workflow["groups"].append(
        {
            "id": 10,
            "title": "3a. Canonical Isaac Identity Memory - Dedicated T2V Reference",
            "bounding": [6940, -1580, 4070, 690],
            "color": "#4f8a8b",
            "font_size": 24,
            "flags": {},
        }
    )
    for group in workflow["groups"]:
        if group["id"] == 3:
            group["title"] = "3. Storyboard T2V Keyframe and First Identity-Conditioned I2V Section"
        elif group["id"] == 4:
            group["title"] = "4. Conditional Isaac Memory + Context-Aware I2V Loop"

    workflow["last_node_id"] = max(node["id"] for node in workflow["nodes"])
    workflow["extra"]["ds"] = {"scale": 0.22, "offset": [140, 510]}
    validate_graph(workflow)
    TARGET.write_text(json.dumps(workflow, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    build()
