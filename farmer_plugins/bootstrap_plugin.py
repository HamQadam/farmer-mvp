import os
import json
from . import utils  # Assuming utils.py exists from the previous step

COMMAND_METADATA = {
    'name': 'bootstrap',
    'description': 'A high-level command to create a new plugin interactively.'
}


def execute(args, farmer_core):
    print("--- Bootstrapping a New Plugin ---")

    # Path to the specialized seed
    seed_path = "seeds/plugin_generator.seed"
    if not os.path.exists(seed_path):
        print(f"Error: The bootstrap seed '{seed_path}' was not found.")
        return

    # 1. Interactively get info for the new plugin
    command_name = input("Enter the name of the new command (e.g., 'status'): ")
    command_desc = input("Enter a short description for the new command: ")
    plugin_name = f"{command_name}_plugin"

    # 2. Simulate the 'plant' and 'tend' process internally
    # For simplicity, we directly create and fill the template here.
    # A more advanced version could call the plant/tend plugin functions.

    with open('templates/new_plugin.py.template', 'r') as f:
        content = f.read()

    # Fill placeholders
    content = content.replace('{plugin_name}', plugin_name)
    content = content.replace('{command_name}', command_name)
    content = content.replace('{command_description}', command_desc)
    content = content.replace('{function_logic}', 'pass # Your logic here')  # Default logic

    # 3. Harvest the result directly into the plugins folder
    final_path = os.path.join(farmer_core.plugin_folder, f"{plugin_name}.py")
    with open(final_path, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"\nSuccess! A new plugin has been created at '{final_path}'.")
    print("Run 'reload' to activate the new command.")