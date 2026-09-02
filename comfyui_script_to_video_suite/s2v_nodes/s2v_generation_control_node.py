import re


class GenerationFolder_S2V:
    """Build every video filename prefix from one relative output folder."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "folder_name": (
                    "STRING",
                    {
                        "default": "generation",
                        "multiline": False,
                        "tooltip": "Relative folder under ComfyUI/output. Example: aug_10_run_01",
                    },
                ),
                "filename_suffix": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": False,
                        "tooltip": "Optional suffix for every generated video filename. Example: test",
                    },
                ),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = (
        "root_folder",
        "seed_prefix",
        "first_section_prefix",
        "loop_section_prefix",
        "final_video_prefix",
    )
    FUNCTION = "build"
    CATEGORY = "Script To Video Suite"

    @staticmethod
    def _clean_folder(folder_name):
        value = str(folder_name or "").strip().replace("\\", "/")
        if not value or value.startswith("/") or re.match(r"^[A-Za-z]:", value):
            raise ValueError("Generation folder must be a non-empty relative path.")

        parts = []
        for raw_part in value.split("/"):
            part = raw_part.strip()
            if not part or part == ".":
                continue
            if part == "..":
                raise ValueError("Generation folder cannot contain '..'.")
            part = re.sub(r"[^A-Za-z0-9._ -]+", "_", part).strip(" .")
            if not part:
                raise ValueError("Generation folder contains an invalid path component.")
            parts.append(part)

        if not parts:
            raise ValueError("Generation folder must contain at least one valid name.")
        return "/".join(parts)

    @staticmethod
    def _clean_suffix(filename_suffix):
        value = str(filename_suffix or "").strip()
        if not value:
            return ""
        if "/" in value or "\\" in value:
            raise ValueError("Filename suffix cannot contain path separators.")
        value = re.sub(r"[^A-Za-z0-9._ -]+", "_", value).strip(" ._-")
        if not value:
            raise ValueError("Filename suffix must contain at least one valid character.")
        return f"_{value}"

    def build(self, folder_name, filename_suffix=""):
        root = self._clean_folder(folder_name)
        suffix = self._clean_suffix(filename_suffix)
        print(f"Generation output folder: output/{root}/", flush=True)
        return (
            root,
            f"{root}/seed/seed{suffix}",
            f"{root}/sections/first{suffix}",
            f"{root}/sections/loop{suffix}",
            f"{root}/final/video{suffix}",
        )
