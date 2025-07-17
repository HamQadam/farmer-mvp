import os
import json
import uuid
from . import utils  # Import from the local utils.py

COMMAND_METADATA = {
    'name': 'plant',
    'description': 'Plants a seed in a field to create a new instance.'
}


def execute(args, farmer_core):
    if len(args) < 3 or args[1] != '--on':
        print("Usage: plant <seed_path> --on <field_path>")
        return

    seed_path, field_path = args[0], args[2]

    if not os.path.exists(seed_path):
        print(f"Error: Seed not found at '{seed_path}'.")
        return
    if not os.path.exists(field_path):
        os.makedirs(field_path)

    with open(seed_path, 'r', encoding='utf-8') as f:
        seed_data = json.load(f)

    potential_content = ""
    if "potential_path" in seed_data:
        template_path = os.path.join(os.path.dirname(seed_path), seed_data["potential_path"])
        with open(template_path, 'r', encoding='utf-8') as f:
            potential_content = f.read()

    instance_id = "instance_" + uuid.uuid4().hex[:8]
    instance_path = os.path.join(field_path, f"{instance_id}.tmp")
    with open(instance_path, 'w', encoding='utf-8') as f:
        f.write(potential_content)

    meta_data = utils.read_field_meta(field_path)
    meta_data["instances"][instance_id] = {"seed": seed_path, "filename": f"{instance_id}.tmp", "status": "Planted"}
    utils.write_field_meta(field_path, meta_data)

    print(f"Planting successful. New instance ID: {instance_id}")