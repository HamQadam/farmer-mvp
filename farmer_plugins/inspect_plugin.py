import os
import json
import re

COMMAND_METADATA = {
    'name': 'inspect',
    'description': 'Inspects a seed to see its description and required placeholders.'
}


def execute(args, farmer_core):
    if not args:
        print("Usage: inspect <seed_path>")
        return
    seed_path = args[0]
    if not os.path.exists(seed_path):
        print(f"Error: Seed not found at '{seed_path}'.")
        return

    with open(seed_path, 'r', encoding='utf-8') as f:
        seed_data = json.load(f)

    print(f"--- Inspecting Seed: {os.path.basename(seed_path)} ---")
    print(f"Description: {seed_data.get('description', 'N/A')}")

    if "potential_path" in seed_data:
        template_path = os.path.join(os.path.dirname(seed_path), seed_data["potential_path"])
        if not os.path.exists(template_path):
            print("Warning: Template file not found.")
            return
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        placeholders = sorted(list(set(re.findall(r"\{(.+?)\}", content))))
        if placeholders:
            print("Required placeholders:")
            for p in placeholders:
                print(f"  - {p}")
        else:
            print("This template has no placeholders.")