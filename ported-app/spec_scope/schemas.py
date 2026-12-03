"""Tool allowlists per role and their JSON schemas for the model."""

TEXT, LINE = {"type": "string"}, {"type": "integer", "minimum": 1}
SCHEMAS = {
    "read_file": ("Read one workspace file.", {"path": TEXT}, []),
    "list_files": ("List workspace files.", {}, []),
    "write_file": ("Create or replace a file.",
                   {"path": TEXT, "content": TEXT}, []),
    "edit_file": ("Replace text that occurs exactly once in a file.",
                  {"path": TEXT, "old": TEXT, "new": TEXT}, []),
    "move_file": ("Move a file inside the workspace.",
                  {"source": TEXT, "destination": TEXT}, []),
    "delete_file": ("Delete a workspace file.", {"path": TEXT}, []),
    "submit_file": ("Queue a source/spec pair for annotation. Nonblocking; "
                    "not approval, completion or a lock.",
                    {"path": TEXT}, []),
    "annotate": ("Record ONE correspondence between a spec line range and a "
                 "source line range (1-based, inclusive).",
                 {"spec_start": LINE, "spec_end": LINE, "code_start": LINE,
                  "code_end": LINE, "note": TEXT}, ["note"]),
    "finish_annotations": ("Finalize this job. Call once, last.", {}, []),
}
READ_ONLY = ["read_file", "list_files"]
ALLOWED = {
    "Coder": READ_ONLY + ["write_file", "edit_file", "move_file",
                          "delete_file", "submit_file"],
    "Annotator": READ_ONLY + ["annotate", "finish_annotations"],
}


def tool_schemas(role):
    result = []
    for name in ALLOWED[role]:
        description, properties, optional = SCHEMAS[name]
        required = [key for key in properties if key not in optional]
        result.append({"type": "function", "function": {
            "name": name, "description": description,
            "parameters": {"type": "object", "properties": properties,
                           "required": required}}})
    return result
