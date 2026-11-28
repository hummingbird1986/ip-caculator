"""Build the app's program file (IP Caculator.hpappprgm) from src/ipcalc.py.

The HP Prime program file is: header (0x98 bytes, with 3 length fields),
the source as UTF-16LE text, then a fixed trailer. The existing file in the
app folder is used as the template, so header and trailer stay intact.

usage: python3 src/build_prgm.py            build the app program
       python3 src/build_prgm.py --check F  round-trip self test on file F
"""
import os, struct, sys

TEXT_START = 0x98
FIELDS = {0x30: 0x66, 0x38: 0x5E, 0x90: 0x06}   # offset -> text_bytes + k

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, "..", "IP Caculator.hpappdir", "IP Caculator.hpappprgm")


def split(data):
    """Return header, text bytes, trailer (starting at the 00 00 terminator)."""
    i = TEXT_START
    while i + 2 <= len(data) and data[i:i + 2] != b"\x00\x00":
        i += 2
    if i + 2 > len(data):
        raise ValueError("no text terminator found")
    header, text, trailer = data[:TEXT_START], data[TEXT_START:i], data[i:]
    for off, k in FIELDS.items():
        got = struct.unpack_from("<I", header, off)[0]
        if got != len(text) + k:
            raise ValueError("unexpected layout at 0x%x: %d vs %d" % (off, got, len(text) + k))
    return header, text, trailer


def build(template, source_text):
    header, _, trailer = split(template)
    text = source_text.replace("\r\n", "\n").encode("utf-16-le")
    header = bytearray(header)
    for off, k in FIELDS.items():
        struct.pack_into("<I", header, off, len(text) + k)
    return bytes(header) + text + trailer


def wrapped_source():
    code = open(os.path.join(HERE, "ipcalc.py"), encoding="utf-8").read().rstrip("\n")
    return ("#PYTHON IPApp\n" + code + "\n\nmain()\n#END\n\n"
            "EXPORT START()\nBEGIN\n PYTHON(IPApp);\nEND;\n")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--check":
        data = open(sys.argv[2], "rb").read()
        _, text, _ = split(data)
        assert build(data, text.decode("utf-16-le")) == data, "round-trip mismatch"
        print("round-trip OK:", sys.argv[2])
    else:
        data = build(open(APP, "rb").read(), wrapped_source())
        open(APP, "wb").write(data)
        print("wrote", os.path.normpath(APP), len(data), "bytes")
