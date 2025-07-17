import os
import json
import re
from . import utils

COMMAND_METADATA = {
    'name': 'tend',
    'description': 'Tends to an instance, filling its placeholders interactively.'
}


def execute(args, farmer_core):
    if len(args) < 3 or args[1] != '--on':
        print("Usage: tend <instance_id> --on <field_path>")
        return

    instance_id, field_path = args[0], args[2]

    meta_data = utils.read_field_meta(field_path)
    if instance_id not in meta_data["instances"]:
        print(f"Error: Instance '{instance_id}' not found.")
        return

    instance_info = meta_data["instances"][instance_id]
    instance_path = os.path.join(field_path, instance_info["filename"])

    with open(instance_path, 'r', encoding='utf-8') as f:
        content = f.read()

    data_to_apply = {}
    print(f"Entering interactive mode for instance '{instance_id}':")
    placeholders = sorted(list(set(re.findall(r"\{(.+?)\}", content))))
    if not placeholders:
        print("No placeholders found to fill.")
    else:
        for p in placeholders:
            value = input(f"  Enter value for '{p}': ")
            data_to_apply[p] = value

    for key, value in data_to_apply.items():
        content = content.replace("{" + str(key) + "}", str(value))

    with open(instance_path, 'w', encoding='utf-8') as f:
        f.write(content)

    instance_info["status"] = "Tended"
    utils.write_field_meta(field_path, meta_data)
    print(f"Tending successful. Instance '{instance_id}' has grown.")