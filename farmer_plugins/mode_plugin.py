COMMAND_METADATA = {
    'name': 'mode',
    'description': "Changes the farmer's operational mode."
}

def execute(args, farmer_core):
    if not args:
        print(f"Current mode: {farmer_core.mode}")
        print("Usage: mode set <new_mode> | mode reset")
        return

    sub_command = args[0]
    if sub_command == 'set' and len(args) > 1:
        new_mode = args[1]
        farmer_core.mode = new_mode
        print(f"Mode changed to: {farmer_core.mode}")
    elif sub_command == 'reset':
        farmer_core.mode = 'default'
        print("Mode reset to 'default'.")
    else:
        print(f"Invalid subcommand. Usage: mode set <new_mode> | mode reset")