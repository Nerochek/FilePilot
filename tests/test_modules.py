import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).parent.parent / "src"


def test_func_does_not_load_ui():
    code = "import sys, func; sys.exit('ui' in sys.modules)"

    result = subprocess.run([sys.executable, "-c", code], cwd=SRC, check=False)

    assert result.returncode == 0
