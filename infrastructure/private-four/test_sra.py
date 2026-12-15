from io import BytesIO

from sra_stage import split


def record(k):
    return b"@" + k + b"\n" + b"A" * 100 + b"\n+\n" + b"I" * 100 + b"\n"


a, b = record(b"x/1"), record(b"x/2")
files = [BytesIO(), BytesIO()]
assert split(BytesIO(a + b), files, 1) == (1, 200)
assert [f.getvalue() for f in files] == [a, b]
for data in [a, a + record(b"y/2"), a + b[:-1], a + b + a + b]:
    try:
        split(BytesIO(data), [None, None], 1)
    except ValueError:
        pass
    else:
        raise AssertionError
print("Pair validation passed")


def record125(k):
    return b"@" + k + b"\n" + b"A" * 125 + b"\n+\n" + b"I" * 125 + b"\n"


a, b = record125(b"x/1"), record125(b"x/2")
assert split(BytesIO(a + b), [None, None], 1, 125) == (1, 250)
try:  # 125-base reads are rejected at the default 100-base length
    split(BytesIO(a + b), [None, None], 1)
except ValueError:
    pass
else:
    raise AssertionError
