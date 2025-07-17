COMMAND_METADATA = {
    'name': 'reload',
    'description': 'Reloads all plugins from the plugins folder.'
}

def execute(args, farmer_core):
    print("Reloading plugins...")
    farmer_core.load_plugins()
    print(f"Plugins reloaded. Found {len(farmer_core.commands)-1} commands.") # -1 for help