import os
from . import utils

COMMAND_METADATA = {
    'name': 'harvest',
    'description': 'Harvests a mature instance into a final product file.'
}


def execute(args, farmer_core):
    if len(args) < 5 or args[1] != '--on' or args[3] != '--as':
        print("Usage: harvest <instance_id> --on <field_path> --as <product_name>")
        return

    instance_id, field_path, final_name = args[0], args[2], args[4]

    meta_data = utils.read_field_meta(field_path)
    if instance_id not in meta_data["instances"]:
        print(f"Error: Instance '{instance_id}' not found.")
        return

    instance_info = meta_data["instances"][instance_id]
    temp_path = os.path.join(field_path, instance_info["filename"])
    final_path = os.path.join(field_path, final_name)
    os.rename(temp_path, final_path)

    instance_info["status"] = "Harvested"
    instance_info["product_name"] = final_name
    utils.write_field_meta(field_path, meta_data)
    print(f"Harvest successful. Product is ready at '{final_path}'.")