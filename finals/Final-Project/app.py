# Entry point for hosting (Vercel and similar). The main file has a hyphen
# in its name, so it can't be imported the usual way; load it by path.
import importlib.util
import pathlib
import sys

_path = pathlib.Path(__file__).with_name('HarmonyHub-omyaasree.py')
_spec = importlib.util.spec_from_file_location('harmonyhub', _path)
_module = importlib.util.module_from_spec(_spec)
sys.modules['harmonyhub'] = _module
_spec.loader.exec_module(_module)

app = _module.app
