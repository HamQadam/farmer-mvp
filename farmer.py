# farmer.py - The new, modular core
import sys
import os
import importlib
import shlex
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.completion import Completer, Completion, FuzzyCompleter


class FarmerCore:
    """The central brain that loads and manages plugins."""

    def __init__(self, plugin_folder="farmer_plugins"):
        self.plugin_folder = plugin_folder
        self.commands = {}
        # Ensure the plugin folder is in Python's path
        sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
        self.load_plugins()
        self.mode = "default"  # Add a state for the current mode

    def load_plugins(self):
        """Scans the plugin folder, loads/reloads modules, and registers commands."""
        self.commands = {}
        if not os.path.exists(self.plugin_folder):
            print(f"Warning: Plugin folder '{self.plugin_folder}' not found.")
            return

        for filename in os.listdir(self.plugin_folder):
            if filename.endswith(".py") and not filename.startswith("__"):
                module_name = f"{self.plugin_folder}.{filename[:-3]}"

                if module_name in sys.modules:
                    module = importlib.reload(sys.modules[module_name])
                else:
                    module = importlib.import_module(module_name)

                if hasattr(module, "COMMAND_METADATA") and hasattr(module, "execute"):
                    meta = module.COMMAND_METADATA
                    cmd_name = meta['name']
                    self.commands[cmd_name] = module.execute


class FarmerCompleter(Completer):
    """Provides context-aware completions for the shell."""

    def __init__(self, farmer_core):
        self.farmer_core = farmer_core

    def get_completions(self, document, complete_event):
        text_before_cursor = document.text_before_cursor
        word_before_cursor = document.get_word_before_cursor()

        if " " not in text_before_cursor:
            for cmd_name in self.farmer_core.commands.keys():
                if cmd_name.startswith(word_before_cursor):
                    yield Completion(cmd_name, start_position=-len(word_before_cursor))


def shell():
    """Starts the advanced interactive shell."""
    print("Welcome to Farmer v2.0 (Modular Ecosystem). Type 'help' or press Tab for suggestions.")
    farmer_core = FarmerCore()
    session = PromptSession(history=FileHistory('.farmer_history'))

    # The 'help' command is special and handled by the shell itself
    farmer_core.commands['help'] = lambda args, core: print_help(core)

    while True:
        try:
            # Create a dynamic prompt based on the current mode
            prompt_text = f"farmer({farmer_core.mode})> "

            # Refresh the completer in each loop to catch reloaded commands
            completer = FuzzyCompleter(FarmerCompleter(farmer_core))
            line = session.prompt(prompt_text, completer=completer, complete_while_typing=True)
            
            if line.lower() in ["exit", "quit"]: break
            if not line: continue

            parts = shlex.split(line)
            command_name = parts[0]
            args = parts[1:]

            if command_name in farmer_core.commands:
                farmer_core.commands[command_name](args, farmer_core)
            else:
                print(f"Unknown command: '{command_name}'. Try 'reload' if you just added a plugin.")

        except (KeyboardInterrupt, EOFError):
            print("\nExiting shell.")
            break
        except Exception as e:
            print(f"An error occurred: {e}")


def print_help(farmer_core):
    print("\nAvailable Commands:")
    for cmd_name in sorted(farmer_core.commands.keys()):
        print(f"  - {cmd_name}")
    print("\nTip: Use Tab for autocompletion.")


if __name__ == "__main__":
    shell()