"""Does the bit-storage probe work against a real database, not a monkeypatch?

Builds a tiny real Mnemosyne database under each MNEMOSYNE_VEC_TYPE and asks the adapter's probe.
Usage: VT=bit python bit_probe.py <dir with the mnemosyne_hermes package>  (VT unset, int8, float32 or bit)
Run it with env -i so no MNEMOSYNE_* variable of your shell leaks in.
"""
import os
import sys
import tempfile

home = tempfile.mkdtemp(prefix="bitprobe-")
os.environ["HERMES_HOME"] = home
os.environ["MNEMOSYNE_DATA_DIR"] = home
if os.environ.get("VT"):
    os.environ["MNEMOSYNE_VEC_TYPE"] = os.environ["VT"]
sys.path.insert(0, sys.argv[1])

import mnemosyne_hermes as mh  # noqa: E402
from mnemosyne.core import beam as core_beam  # noqa: E402

b = core_beam.BeamMemory(session_id="probe", db_path=os.path.join(home, "p.db"))
b.remember("the kiln holds peak temperature for twenty minutes", source="fact")
print(
    "VEC_TYPE setting:", core_beam.VEC_TYPE,
    "| working:", core_beam._effective_vec_type(b.conn, "vec_working"),
    "| episodes:", core_beam._effective_vec_type(b.conn, "vec_episodes"),
    "| adapter says dense_score is cosine:", mh._beam_dense_is_cosine(b),
)
