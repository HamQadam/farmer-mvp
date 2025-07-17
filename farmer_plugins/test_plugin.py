# Plugin: test_plugin

COMMAND_METADATA = {
    'name': 'test',
    'description': 'just print test message'
}

def execute(args, farmer_core):
    """
    just print test message
    """
    print(f"Executing 'test' command...")
    print("hello from new world")
    # Your logic goes here
    # You can access arguments via the 'args' list
    # You can access the farmer core via the 'farmer_core' object