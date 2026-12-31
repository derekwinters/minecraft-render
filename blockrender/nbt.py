"""Minimal NBT (Minecraft's Named Binary Tag format) writer and reader.

Standard library only. Python values map to tags like this when writing:

    Byte(1), Short(2), Int(3), Long(4), Float(5), Double(6)   explicit wrappers
    int                        -> TAG_Int
    float                      -> TAG_Double
    str                        -> TAG_String
    dict                       -> TAG_Compound (insertion order kept)
    List(tag_type, [...])      -> TAG_List of the given element type
    list                       -> TAG_List, element type guessed from the items
    IntArray([...]), LongArray([...]), ByteArray(b'...')

`read()` returns plain Python values (int, float, str, dict, list) with
arrays as IntArray / LongArray / ByteArray, so files can be checked in tests.
Files are gzip-compressed big-endian NBT (Java Edition) with an unnamed (or
named) root; `little=True` reads and writes little-endian NBT, uncompressed by
default (Bedrock Edition, e.g. .mcstructure).
"""
from __future__ import annotations

import gzip
import io
import struct

END, BYTE, SHORT, INT, LONG, FLOAT, DOUBLE, BYTE_ARRAY, STRING, LIST, COMPOUND, \
    INT_ARRAY, LONG_ARRAY = range(13)


class _Num:
    tag = None
    __slots__ = ('v',)

    def __init__(self, v):
        self.v = v

    def __eq__(self, o):
        return (o.v if isinstance(o, _Num) else o) == self.v

    def __repr__(self):
        return f'{type(self).__name__}({self.v!r})'


class Byte(_Num):
    tag = BYTE


class Short(_Num):
    tag = SHORT


class Int(_Num):
    tag = INT


class Long(_Num):
    tag = LONG


class Float(_Num):
    tag = FLOAT


class Double(_Num):
    tag = DOUBLE


class IntArray(list):
    tag = INT_ARRAY


class LongArray(list):
    tag = LONG_ARRAY


class ByteArray(bytes):
    tag = BYTE_ARRAY


class List(list):
    """A TAG_List with an explicit element type (needed for empty lists)."""

    def __init__(self, tag_type, items=()):
        super().__init__(items)
        self.tag_type = tag_type


def _tag_of(v):
    if isinstance(v, (_Num, IntArray, LongArray, ByteArray)):
        return v.tag
    if isinstance(v, bool):
        return BYTE
    if isinstance(v, int):
        return INT
    if isinstance(v, float):
        return DOUBLE
    if isinstance(v, str):
        return STRING
    if isinstance(v, dict):
        return COMPOUND
    if isinstance(v, list):
        return LIST
    raise TypeError(f'no NBT tag for {type(v).__name__}')


def _w_str(out, s, e='>'):
    b = s.encode('utf-8')          # (modified UTF-8 only differs for NUL / astral chars)
    out.write(struct.pack(e + 'H', len(b)))
    out.write(b)


def _w_payload(out, tag, v, e='>'):
    if isinstance(v, _Num):
        v = v.v
    if tag == BYTE:
        out.write(struct.pack(e + 'b', int(v)))
    elif tag == SHORT:
        out.write(struct.pack(e + 'h', v))
    elif tag == INT:
        out.write(struct.pack(e + 'i', v))
    elif tag == LONG:
        out.write(struct.pack(e + 'q', v))
    elif tag == FLOAT:
        out.write(struct.pack(e + 'f', v))
    elif tag == DOUBLE:
        out.write(struct.pack(e + 'd', v))
    elif tag == BYTE_ARRAY:
        out.write(struct.pack(e + 'i', len(v)))
        out.write(bytes(v))
    elif tag == STRING:
        _w_str(out, v, e)
    elif tag == LIST:
        et = getattr(v, 'tag_type', None)
        if et is None:
            et = _tag_of(v[0]) if v else END
        out.write(struct.pack(e + 'bi', et, len(v)))
        for item in v:
            _w_payload(out, et, item, e)
    elif tag == COMPOUND:
        for k, item in v.items():
            t = _tag_of(item)
            out.write(struct.pack(e + 'b', t))
            _w_str(out, k, e)
            _w_payload(out, t, item, e)
        out.write(b'\x00')
    elif tag == INT_ARRAY:
        out.write(struct.pack(f'{e}i{len(v)}i', len(v), *v))
    elif tag == LONG_ARRAY:
        out.write(struct.pack(f'{e}i{len(v)}q', len(v), *v))
    else:
        raise ValueError(tag)


def dumps(root: dict, name='', little=False) -> bytes:
    """Uncompressed NBT bytes for a root compound (big-endian as in Java
    Edition, or little-endian as in Bedrock Edition files)."""
    e = '<' if little else '>'
    out = io.BytesIO()
    out.write(struct.pack(e + 'b', COMPOUND))
    _w_str(out, name, e)
    _w_payload(out, COMPOUND, root, e)
    return out.getvalue()


def write(path, root: dict, name='', little=False, compress=None):
    """Write an NBT file: gzip-compressed big-endian by default (mtime 0, so
    output is reproducible); `little=True` writes little-endian, uncompressed
    unless `compress=True` (Bedrock's .mcstructure is uncompressed)."""
    data = dumps(root, name, little)
    if compress is None:
        compress = not little
    with open(path, 'wb') as f:
        if not compress:
            f.write(data)
            return
        with gzip.GzipFile(fileobj=f, mode='wb', mtime=0) as g:
            g.write(data)


# ---------------------------------------------------------------- reader
class _R:
    def __init__(self, data, little=False):
        self.d, self.i = data, 0
        self.e = '<' if little else '>'

    def take(self, fmt):
        fmt = self.e + fmt[1:]
        v = struct.unpack_from(fmt, self.d, self.i)
        self.i += struct.calcsize(fmt)
        return v

    def string(self):
        (n,) = self.take('>H')
        s = self.d[self.i:self.i + n].decode('utf-8')
        self.i += n
        return s

    def payload(self, tag):
        if tag == BYTE:
            return self.take('>b')[0]
        if tag == SHORT:
            return self.take('>h')[0]
        if tag == INT:
            return self.take('>i')[0]
        if tag == LONG:
            return self.take('>q')[0]
        if tag == FLOAT:
            return self.take('>f')[0]
        if tag == DOUBLE:
            return self.take('>d')[0]
        if tag == BYTE_ARRAY:
            (n,) = self.take('>i')
            v = ByteArray(self.d[self.i:self.i + n])
            self.i += n
            return v
        if tag == STRING:
            return self.string()
        if tag == LIST:
            et, n = self.take('>bi')
            return List(et, [self.payload(et) for _ in range(n)])
        if tag == COMPOUND:
            out = {}
            while True:
                (t,) = self.take('>b')
                if t == END:
                    return out
                k = self.string()
                out[k] = self.payload(t)
        if tag == INT_ARRAY:
            (n,) = self.take('>i')
            return IntArray(self.take(f'>{n}i'))
        if tag == LONG_ARRAY:
            (n,) = self.take('>i')
            return LongArray(self.take(f'>{n}q'))
        raise ValueError(f'bad tag {tag}')


def loads(data: bytes, little=False):
    """(root name, root compound) from uncompressed NBT bytes."""
    r = _R(data, little)
    (t,) = r.take('>b')
    if t != COMPOUND:
        raise ValueError('root is not a compound')
    name = r.string()
    return name, r.payload(COMPOUND)


def read(path, little=False):
    """Root compound of a (gzip-compressed or raw) NBT file; `little=True` for
    little-endian (Bedrock) files."""
    with open(path, 'rb') as f:
        data = f.read()
    if data[:2] == b'\x1f\x8b':
        data = gzip.decompress(data)
    return loads(data, little)[1]
