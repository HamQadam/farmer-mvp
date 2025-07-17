# farmer_plugins/utils.py
import os
import json

def get_field_meta_path(field_path):
    """Returns the path to the field's metadata file."""
    return os.path.join(field_path, '.farm_meta.json')

def read_field_meta(field_path):
    """Reads a field's metadata. If it doesn't exist, creates a new one."""
    meta_path = get_field_meta_path(field_path)
    if not os.path.exists(meta_path):
        return {"instances": {}}
    try:
        with open(meta_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return {"instances": {}}

def write_field_meta(field_path, meta_data):
    """Writes to a field's metadata file."""
    meta_path = get_field_meta_path(field_path)
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump(meta_data, f, indent=4)