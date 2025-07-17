import os
import json

COMMAND_METADATA = {
    'name': 'create-seed',
    'description': 'Interactively creates a new seed file and its template.'
}


def execute(args, farmer_core):
    print("--- Creating a new seed ---")
    seed_name = input("Enter a name for the new seed (e.g., my_new_idea): ")
    if not seed_name:
        print("Seed name cannot be empty.")
        return

    seed_desc = input("Enter a short description: ")
    template_filename = input("Enter the template filename (e.g., my_template.txt): ")
    if not template_filename:
        print("Template filename cannot be empty.")
        return

    print(
        "Enter the template content. Press Ctrl+D (on Linux/macOS) or Ctrl+Z then Enter (on Windows) when you are done.")
    potential_lines = []
    while True:
        try:
            line = input()
            potential_lines.append(line)
        except EOFError:
            break
    potential = "\n".join(potential_lines)

    templates_dir = 'templates'
    seeds_dir = 'seeds'
    template_path = os.path.join(templates_dir, template_filename)
    seed_path = os.path.join(seeds_dir, f'{seed_name}.seed')

    if not os.path.exists(templates_dir): os.makedirs(templates_dir)
    if not os.path.exists(seeds_dir): os.makedirs(seeds_dir)

    with open(template_path, 'w', encoding='utf-8') as f:
        f.write(potential)

    seed_data = {
        'description': seed_desc,
        'potential_path': f'../{templates_dir}/{template_filename}'
    }
    with open(seed_path, 'w', encoding='utf-8') as f:
        json.dump(seed_data, f, indent=4)

    print(f"\nSuccess! New seed created at '{seed_path}' and its template at '{template_path}'.")