"""Kokoro-82M (Apache-2.0 weights) used only as a tool: we feed it raw phonemes of an invented language, so nobody real is speaking and no real words are said."""
from common import *
import onnxruntime as ort
M = W + "/models/"
_v = json.load(open(M + "kconfig.json"))["vocab"]; _s = None; _voices = None
def sess():
    global _s, _voices
    if _s is None:
        o = ort.SessionOptions(); o.intra_op_num_threads = 2; o.inter_op_num_threads = 1; _s = ort.InferenceSession(M + "kokoro-v1.0.onnx", o, providers=["CPUExecutionProvider"]); _voices = np.load(M + "voices-v1.0.bin")
    return _s, _voices
def say(ph, voice="bm_george", speed=1.0):
    """voice: name or {name: weight}. returns 24k mono float"""
    s, V = sess(); toks = [_v[c] for c in ph if c in _v]; miss = [c for c in ph if c not in _v]
    if miss: print("missing phonemes", miss)
    st_ = V[voice] if isinstance(voice, str) else sum(V[k] * w for k, w in voice.items()); ref = st_[len(toks)].reshape(1, -1).astype(np.float32); ins = {i.name for i in s.get_inputs()}
    f = {"style": ref, "speed": np.array([speed], np.float32)}; 
    if "tokens" in ins: f["tokens"] = np.array([[0, *toks, 0]], np.int64)
    else: f["input_ids"] = np.array([[0, *toks, 0]], np.int64); f["speed"] = np.array([speed], np.int32 if "int" in [i.type for i in s.get_inputs() if i.name == "speed"][0] else np.float32)
    return s.run(None, f)[0].astype(np.float32).ravel()
def say44(ph, voice, speed=1.0): return sg.resample_poly(say(ph, voice, speed), 147, 80).astype(np.float64)
