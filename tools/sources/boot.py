# makes the user-site packages importable under `python -I`
import sys, site, warnings
warnings.filterwarnings("ignore")
p = site.getusersitepackages()
if p not in sys.path: sys.path.append(p)
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception: pass
