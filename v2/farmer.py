# farmer.py - The final, evolved version with an advanced shell
import sys
import json
import os
import uuid
import datetime
import re
import shlex
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.completion import Completer, Completion, FuzzyCompleter
from prompt_toolkit.styles import Style

# --- Custom Completer for the Farmer Shell ---

class FarmerCompleter(Completer):
    def get_completions(self, document, complete_event):
        text = document.text_before_cursor
        words = text.split()

        # Complete the main commands
        if len(words) == 1 and not text.endswith(' '):
            commands = ["plant", "tend", "harvest", "create-seed", "graft", "inspect", "help", "exit"]
            for cmd in commands:
                if cmd.startswith(words[0]):
                    yield Completion(cmd, start_position=-len(words[0]))
            return

        # Context-aware completion
        if len(words) > 1:
            command = words[0]
            # Autocomplete seed paths for 'plant' and 'inspect'
            if command in ["plant", "inspect"] and (len(words) == 2 or (len(words) == 1 and text.endswith(' '))):
                seed_dir = 'seeds/'
                if os.path.exists(seed_dir):
                    for filename in os.listdir(seed_dir):
                        if filename.endswith(".seed"):
                            full_path = os.path.join(seed_dir, filename)
                            if full_path.startswith(words[1]):
                                yield Completion(full_path, start_position=-len(words[1]))
            # Autocomplete instance IDs for 'tend' and 'harvest'
            elif command in ["tend", "harvest"] and (len(words) == 2 or (len(words) == 1 and text.endswith(' '))):
                # This requires knowing the field, which is complex.
                # For simplicity, we can list all known instances.
                # A more advanced version would parse the --on argument first.
                pass # This is a good place for future improvement

# --- Helper Functions (No changes from previous version) ---
def get_field_meta_path(field_path):
    return os.path.join(field_path, '.farm_meta.json')

def read_field_meta(field_path):
    meta_path = get_field_meta_path(field_path)
    if not os.path.exists(meta_path): return {"instances": {}}
    try:
        with open(meta_path, 'r', encoding='utf-8') as f: return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError): return {"instances": {}}

def write_field_meta(field_path, meta_data):
    meta_path = get_field_meta_path(field_path)
    with open(meta_path, 'w', encoding='utf-8') as f: json.dump(meta_data, f, indent=4)

# --- Core Protocol Actions (Functions are the same, just print statements in English) ---

def plant(seed_path, field_path):
    if not os.path.exists(seed_path):
        print(f"Error: Seed not found at '{seed_path}'.")
        return
    if not os.path.exists(field_path):
        print(f"Field does not exist at '{field_path}'. Creating it...")
        os.makedirs(field_path)
    with open(seed_path, 'r', encoding='utf-8') as f: seed_data = json.load(f)
    if "potential_path" in seed_data:
        template_path = os.path.join(os.path.dirname(seed_path), seed_data["potential_path"])
        if not os.path.exists(template_path):
            print(f"Error: Potential template file not found at '{template_path}'")
            return
        with open(template_path, 'r', encoding='utf-8') as f: potential_content = f.read()
    else: potential_content = seed_data.get("potential", "")
    instance_id = "instance_" + uuid.uuid4().hex[:8]
    instance_path = os.path.join(field_path, f"{instance_id}.tmp")
    with open(instance_path, 'w', encoding='utf-8') as f: f.write(potential_content)
    meta_data = read_field_meta(field_path)
    meta_data["instances"][instance_id] = {"seed": seed_path, "filename": f"{instance_id}.tmp", "status": "Planted", "planted_at": str(datetime.datetime.now())}
    write_field_meta(field_path, meta_data)
    print(f"Planting successful. Seed '{os.path.basename(seed_path)}' planted in field '{field_path}'.")
    print(f"New instance ID: {instance_id}")

def tend(instance_id, field_path, data_str=None):
    meta_data = read_field_meta(field_path)
    if instance_id not in meta_data["instances"]:
        print(f"Error: Instance '{instance_id}' not found.")
        return
    instance_info = meta_data["instances"][instance_id]
    instance_path = os.path.join(field_path, instance_info["filename"])
    with open(instance_path, 'r', encoding='utf-8') as f: content = f.read()
    data_to_apply = {}
    if data_str:
        try: data_to_apply = json.loads(data_str)
        except json.JSONDecodeError:
            print("Error: --with data must be a valid JSON string.")
            return
    else:
        print(f"Entering interactive mode for instance '{instance_id}':")
        placeholders = sorted(list(set(re.findall(r"\{(.+?)\}", content))))
        if not placeholders: print("No placeholders found to fill.")
        else:
            for p in placeholders:
                value = input(f"  Enter value for '{p}': ")
                data_to_apply[p] = value
    for key, value in data_to_apply.items(): content = content.replace("{" + str(key) + "}", str(value))
    with open(instance_path, 'w', encoding='utf-8') as f: f.write(content)
    instance_info["status"] = "Tended"; instance_info["last_tended_at"] = str(datetime.datetime.now())
    write_field_meta(field_path, meta_data)
    print(f"Tending successful. Instance '{instance_id}' has grown.")

def harvest(instance_id, field_path, final_name):
    meta_data = read_field_meta(field_path)
    if instance_id not in meta_data["instances"]:
        print(f"Error: Instance '{instance_id}' not found.")
        return
    instance_info = meta_data["instances"][instance_id]
    temp_path = os.path.join(field_path, instance_info["filename"])
    final_path = os.path.join(field_path, final_name)
    os.rename(temp_path, final_path)
    instance_info["status"] = "Harvested"; instance_info["product_name"] = final_name
    write_field_meta(field_path, meta_data)
    print(f"Harvest successful. Product is ready at '{final_path}'.")

def create_seed():
    print("--- Creating a new seed ---")
    seed_name = input("Enter a name for the new seed (e.g., my_new_idea): ")
    seed_desc = input("Enter a short description: ")
    template_filename = input("Enter the template filename (e.g., my_template.txt): ")
    potential = input("Enter the template content (for multi-line, edit the file later): ")
    template_path = os.path.join('templates', template_filename)
    seed_path = os.path.join('seeds', f'{seed_name}.seed')
    if not os.path.exists('templates'): os.makedirs('templates')
    with open(template_path, 'w', encoding='utf-8') as f: f.write(potential)
    seed_data = {'description': seed_desc, 'potential_path': f'../templates/{template_filename}'}
    with open(seed_path, 'w', encoding='utf-8') as f: json.dump(seed_data, f, indent=4)
    print(f"\nSuccess! New seed created at '{seed_path}' and its template at '{template_path}'.")

def graft(snippet_path, target_file, marker):
    if not os.path.exists(snippet_path) or not os.path.exists(target_file):
        print("Error: Snippet file or target file not found.")
        return
    with open(snippet_path, 'r', encoding='utf-8') as f: snippet_code = f.read()
    with open(target_file, 'r', encoding='utf-8') as f: target_code = f.read()
    if marker not in target_code:
        print(f"Error: Marker '{marker}' not found in target file.")
        return
    grafted_code = target_code.replace(marker, f'{snippet_code}\n{marker}')
    with open(target_file, 'w', encoding='utf-8') as f: f.write(grafted_code)
    print(f"Graft successful. '{snippet_path}' was grafted into '{target_file}'.")

def inspect_seed(seed_path):
    if not os.path.exists(seed_path):
        print(f"Error: Seed not found at '{seed_path}'.")
        return
    with open(seed_path, 'r', encoding='utf-8') as f: seed_data = json.load(f)
    print(f"--- Inspecting Seed: {os.path.basename(seed_path)} ---")
    print(f"Description: {seed_data.get('description', 'N/A')}")
    if "potential_path" in seed_data:
        template_path = os.path.join(os.path.dirname(seed_path), seed_data["potential_path"])
        if not os.path.exists(template_path):
            print("Warning: Template file not found.")
            return
        with open(template_path, 'r', encoding='utf-8') as f: content = f.read()
        placeholders = sorted(list(set(re.findall(r"\{(.+?)\}", content))))
        if placeholders:
            print("Required placeholders:")
            for p in placeholders: print(f"  - {p}")
        else: print("This template has no placeholders.")
    else: print("This seed has an embedded potential, not an external template.")

def main_cli_logic():
    """The main logic for parsing and executing commands."""
    args = sys.argv[1:]
    if not args:
        print("Welcome to farmer. Enter a command or 'shell' for interactive mode.")
        return
    command = args[0]
    try:
        if command == "plant": plant(args[1], args[args.index("--on") + 1])
        elif command == "tend": tend(args[1], args[args.index("--on") + 1], args[args.index("--with") + 1] if "--with" in args else None)
        elif command == "harvest": harvest(args[1], args[args.index("--on") + 1], args[args.index("--as") + 1])
        elif command == "create-seed": create_seed()
        elif command == "graft": graft(args[1], args[args.index("--to") + 1], args[args.index("--at") + 1])
        elif command == "inspect": inspect_seed(args[1])
        else: print(f"Unknown command: '{command}'")
    except (IndexError, ValueError) as e:
        print(f"Error in parameters for command '{command}'. Use 'help' in the shell for guidance. Error: {e}")

def shell():
    """Starts the farmer's advanced interactive shell."""
    print("Welcome to the Farmer Interactive Shell. Type 'help' or press Tab for suggestions.")
    session = PromptSession(history=FileHistory('.farmer_history'))
    completer = FuzzyCompleter(FarmerCompleter())

    while True:
        try:
            line = session.prompt("farmer> ", completer=completer, complete_while_typing=True)
            if line.lower() in ["exit", "quit"]: break
            if line.lower() == 'help':
                print("\nAvailable Commands: plant, tend, harvest, create-seed, graft, inspect, help, exit")
                print("Usage: <command> [arguments...]")
                print("Example: plant seeds/my.seed --on my_field")
                print("Tip: Use Tab for autocompletion of commands and file paths.")
                continue
            if not line: continue
            sys.argv = [sys.argv[0]] + shlex.split(line)
            main_cli_logic()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting shell.")
            break
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "shell":
        shell()
    else:
        main_cli_logic()