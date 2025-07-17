import os

COMMAND_METADATA = {
    'name': 'graft',
    'description': 'Grafts a code snippet into a target file at a specified marker.'
}


def execute(args, farmer_core):
    if len(args) < 5 or args[1] != '--to' or args[3] != '--at':
        print("Usage: graft <snippet_path> --to <target_file> --at \"<marker>\"")
        return

    snippet_path, target_file, marker = args[0], args[2], args[4]

    if not os.path.exists(snippet_path) or not os.path.exists(target_file):
        print("Error: Snippet file or target file not found.")
        return

    with open(snippet_path, 'r', encoding='utf-8') as f:
        snippet_code = f.read()
    with open(target_file, 'r', encoding='utf-8') as f:
        target_code = f.read()

    if marker not in target_code:
        print(f"Error: Marker '{marker}' not found in target file.")
        return

    grafted_code = target_code.replace(marker, f'{snippet_code}\n{marker}')
    with open(target_file, 'w', encoding='utf-8') as f:
        f.write(grafted_code)
    print(f"Graft successful. '{snippet_path}' was grafted into '{target_file}'.")