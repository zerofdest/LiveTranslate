"""LiveTranslate package initialization."""

import os
import sys

# The startup command sets the prefix before Python imports any modules.
# Direct source imports also redirect subsequent bytecode writes. Frozen
# modules are already compiled, so leave the bundled runtime untouched.
if not getattr(sys, "frozen", False) and sys.pycache_prefix is None:
    sys.pycache_prefix = os.path.join(
        os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "__pycache__"
    )
