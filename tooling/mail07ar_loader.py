"""Load only the checked-in MAIL-07AR actions; never an environment-selected script."""
import importlib.util
import pathlib


def load_extra_operations(context):
    source = pathlib.Path(__file__).with_name("mail07ar-operations-extra.py")
    spec = importlib.util.spec_from_file_location("mail07ar_operations_extra", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.__dict__.update({name: value for name, value in context.items()
                            if not name.startswith("__")})
    return module
