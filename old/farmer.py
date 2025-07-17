import sys
import json
import os
import uuid
import datetime
import re

# --- Core Data Structures ---
# In this simple version, structures are just Python dictionaries.

# --- Helper Functions ---

def get_field_meta_path(field_path):
    """Returns the path to the field's metadata file."""
    return os.path.join(field_path, '.farm_meta.json')

def read_field_meta(field_path):
    """Reads a field's metadata. If it doesn't exist, creates a new one."""
    meta_path = get_field_meta_path(field_path)
    if not os.path.exists(meta_path):
        return {"instances": {}}
    with open(meta_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def write_field_meta(field_path, meta_data):
    """Writes to a field's metadata file."""
    meta_path = get_field_meta_path(field_path)
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump(meta_data, f, indent=4)

# --- Core Protocol Actions ---

def plant(seed_path, field_path):
        """Plants a seed by reading its potential from an external file."""
        # ... (error checking for seed and field remains the same) ...

        with open(seed_path, 'r', encoding='utf-8') as f:
            seed_data = json.load(f)

        # NEW LOGIC: Check for external potential path
        if "potential_path" in seed_data:
            template_path = os.path.join(os.path.dirname(seed_path), seed_data["potential_path"])
            if not os.path.exists(template_path):
                print(f"Error: Potential template file not found at '{template_path}'")
                return
            with open(template_path, 'r', encoding='utf-8') as f:
                potential_content = f.read()
        else:  # Fallback to old method
            potential_content = seed_data.get("potential", "")

        # ... (The rest of the function for creating the instance remains the same) ...
        # ... it just uses 'potential_content' now.
        instance_id = "instance_" + uuid.uuid4().hex[:8]
        instance_filename = f"{instance_id}.tmp"
        instance_path = os.path.join(field_path, instance_filename)

        with open(instance_path, 'w', encoding='utf-8') as f:
            f.write(potential_content)

        meta_data = read_field_meta(field_path)
        meta_data["instances"][instance_id] = {
            "seed": seed_path,
            "filename": instance_filename,
            "status": "Planted",
            "planted_at": str(datetime.datetime.now())
        }
        write_field_meta(field_path, meta_data)

        print(f"Planting successful. Seed '{os.path.basename(seed_path)}' was planted in field '{field_path}'.")
        print(f"New instance ID: {instance_id}")

# def plant(seed_path, field_path):
#     """Plants a seed in a field."""
#     if not os.path.exists(seed_path):
#         print(f"Error: Seed not found at '{seed_path}'.")
#         return
#
#     if not os.path.exists(field_path):
#         print(f"Field does not exist at '{field_path}'. Creating it...")
#         os.makedirs(field_path)
#
#     # Read the seed's content
#     with open(seed_path, 'r', encoding='utf-8') as f:
#         seed_data = json.load(f)
#
#     # Create a new instance
#     instance_id = "instance_" + uuid.uuid4().hex[:8]
#     instance_filename = f"{instance_id}.tmp"
#     instance_path = os.path.join(field_path, instance_filename)
#
#     # Write the seed's potential into the instance file
#     with open(instance_path, 'w', encoding='utf-8') as f:
#         f.write(seed_data.get("potential", ""))
#
#     # Update the field's metadata
#     meta_data = read_field_meta(field_path)
#     meta_data["instances"][instance_id] = {
#         "seed": seed_path,
#         "filename": instance_filename,
#         "status": "Planted",
#         "planted_at": str(datetime.datetime.now())
#     }
#     write_field_meta(field_path, meta_data)
#
#     print(f"Planting successful. Seed '{os.path.basename(seed_path)}' was planted in field '{field_path}'.")
#     print(f"New instance ID: {instance_id}")

def tend(instance_id, field_path, data_str=None):
    """Tends to an instance, either with provided data or interactively."""
    meta_data = read_field_meta(field_path)
    if instance_id not in meta_data["instances"]:
        print(f"Error: Instance '{instance_id}' not found.")
        return

    instance_info = meta_data["instances"][instance_id]
    instance_path = os.path.join(field_path, instance_info["filename"])

    with open(instance_path, 'r', encoding='utf-8') as f:
        content = f.read()

    data_to_apply = {}
    if data_str:  # Old method with --with
        try:
            data_to_apply = json.loads(data_str)
        except json.JSONDecodeError:
            print("Error: --with data must be a valid JSON string.")
            return
    else:  # NEW INTERACTIVE MODE
        print(f"Entering interactive mode for instance '{instance_id}':")
        placeholders = set(re.findall(r"\{(.+?)\}", content))
        if not placeholders:
            print("No placeholders found to fill.")
        else:
            for p in placeholders:
                value = input(f"  Enter value for '{p}': ")
                data_to_apply[p] = value

    # The rest of the logic is the same
    for key, value in data_to_apply.items():
        placeholder = "{" + str(key) + "}"
        content = content.replace(placeholder, str(value))

    with open(instance_path, 'w', encoding='utf-8') as f:
        f.write(content)

    instance_info["status"] = "Tended"
    instance_info["last_tended_at"] = str(datetime.datetime.now())
    write_field_meta(field_path, meta_data)

    print(f"Tending successful. Instance '{instance_id}' has grown.")

# def tend(instance_id, field_path, data_str):
#     """Tends to and grows an instance."""
#     meta_data = read_field_meta(field_path)
#     if instance_id not in meta_data["instances"]:
#         print(f"Error: Instance with ID '{instance_id}' not found in this field.")
#         return
#
#     instance_info = meta_data["instances"][instance_id]
#     instance_path = os.path.join(field_path, instance_info["filename"])
#
#     # Convert the input data from a JSON string
#     try:
#         data_to_apply = json.loads(data_str)
#     except json.JSONDecodeError:
#         print("Error: Input data for --with must be a valid JSON string.")
#         return
#
#     # Read the current content of the instance
#     with open(instance_path, 'r', encoding='utf-8') as f:
#         content = f.read()
#
#     # Substitute data into the content (growth)
#     for key, value in data_to_apply.items():
#         placeholder = "{" + str(key) + "}"
#         content = content.replace(placeholder, str(value))
#
#     # Write the new content
#     with open(instance_path, 'w', encoding='utf-8') as f:
#         f.write(content)
#
#     # Update metadata
#     instance_info["status"] = "Tended"
#     instance_info["last_tended_at"] = str(datetime.datetime.now())
#     write_field_meta(field_path, meta_data)
#
#     print(f"Tending successful. Instance '{instance_id}' has grown.")


def harvest(instance_id, field_path, final_name):
    """Harvests a mature instance."""
    meta_data = read_field_meta(field_path)
    if instance_id not in meta_data["instances"]:
        print(f"Error: Instance with ID '{instance_id}' not found in this field.")
        return

    instance_info = meta_data["instances"][instance_id]
    temp_filename = instance_info["filename"]
    temp_path = os.path.join(field_path, temp_filename)
    final_path = os.path.join(field_path, final_name)

    # Rename the file to its final product name
    os.rename(temp_path, final_path)
    
    # Update metadata
    instance_info["status"] = "Harvested"
    instance_info["product_name"] = final_name
    instance_info["harvested_at"] = str(datetime.datetime.now())
    # We don't remove it from the instance list to preserve its history
    write_field_meta(field_path, meta_data)
    
    print(f"Harvest successful. Product is ready at '{final_path}'.")

# --- Action for: create_seed ---

def create_seed():
   """Interactively creates a new seed file."""
   seed_name = input('Enter a name for the new seed (e.g., my_new_idea): ')
   seed_desc = input('Enter a short description: ')
   seed_potential = input('Enter the potential (the core content or template): ')

   seed_data = {
       'description': seed_desc,
       'potential': seed_potential
   }
   file_path = os.path.join('seeds', f'{seed_name}.seed')
   with open(file_path, 'w', encoding='utf-8') as f:
       json.dump(seed_data, f, indent=4)

   print(f'Success! New seed created at {file_path}')



# --- Action for: graft ---

def graft(snippet_path, target_file, marker):
    """Grafts a code snippet into a target file at a specified marker."""
    with open(snippet_path, 'r', encoding='utf-8') as f:
        snippet_code = f.read()


    with open(target_file, 'r', encoding='utf-8') as f:
        target_code = f.read()

    grafted_code = target_code.replace(marker, f'{snippet_code}\n{marker}')

    with open(target_file, 'w', encoding='utf-8') as f:
        f.write(grafted_code)

    print(f'Successfully grafted {{snippet_path}} into {{target_file}} at marker {{marker}}.')


# --- Shell ---

def main_cli_logic():
    """The main logic for parsing and executing commands."""
    args = sys.argv[1:]
    if not args:
        print("Welcome to farmer. Enter your command or 'shell' for interactive mode.")
        return  # Changed from sys.exit

    command = args[0]

    try:
        if command == "plant":
            # farmer plant <seed_path> --on <field_path>
            seed_path = args[1]
            on_index = args.index("--on")
            field_path = args[on_index + 1]
            plant(seed_path, field_path)

        elif command == "tend":
            # farmer tend <instance_id> --on <field_path> --with <json_string>
            instance_id = args[1]
            on_index = args.index("--on")
            field_path = args[on_index + 1]
            with_index = args.index("--with")
            data_str = args[with_index + 1]
            tend(instance_id, field_path, data_str)

        elif command == "harvest":
            # farmer harvest <instance_id> --on <field_path> --as <final_name>
            instance_id = args[1]
            on_index = args.index("--on")
            field_path = args[on_index + 1]
            as_index = args.index("--as")
            final_name = args[as_index + 1]
            harvest(instance_id, field_path, final_name)

        elif command == "create-seed":
            create_seed()

        elif command == "graft":
            # farmer graft <snippet_path> --to <target_file> --at <marker_string>
            snippet_path = args[1]
            to_index = args.index('--to')
            target_file = args[to_index + 1]
            at_index = args.index('--at')
            marker = args[at_index + 1]
            graft(snippet_path, target_file, marker)

        else:
            print(f"Unknown command: '{command}'")

    except (IndexError, ValueError) as e:
        print(e)
        print("Error in input parameters. Command structures are:")
        print("  plant <seed_path> --on <field_path>")
        print("  tend <instance_id> --on <field_path> --with <json_string>")
        print("  harvest <instance_id> --on <field_path> --as <final_name>")


def shell():
        """Starts the farmer's interactive shell."""
        print("Welcome to the Farmer Interactive Shell. Type 'help' for commands, 'exit' to quit.")
        while True:
            try:
                line = input("farmer> ")
                if line.lower() in ["exit", "quit"]:
                    break
                if line.lower() == 'help':
                    print("Commands: plant, tend, harvest, create-seed, graft, shell, help, exit")
                    continue
                if not line:
                    continue

                # Super simple command processing.
                # A real implementation would use a better parser.
                sys.argv = [sys.argv[0]] + line.split()
                main_cli_logic()  # We need to refactor the main block into a function

            except (KeyboardInterrupt, EOFError):
                print("\nExiting shell.")
                break
            except Exception as e:
                print(f"An error occurred: {e}")

# --- Command-Line Interface Parser ---

if __name__ == "__main__":
        if len(sys.argv) > 1 and sys.argv[1] == "shell":
            shell()
        else:
            main_cli_logic()
    


