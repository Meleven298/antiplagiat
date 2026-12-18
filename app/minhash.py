import hashlib
import re

import numpy as np

from app.minhash_core import MinHash, LSH

NUM_PERM = 120
BANDS = 24
ROWS = 5
SHINGLE = 3

_mh = MinHash(num_perm=NUM_PERM)


def normalize(text: str) -> list[str]:
    """Текст - список слов."""
    return re.findall(r"\w+", text.lower().replace("ё", "е"))


def stable_hash(s: str) -> int:
    """Строка - число."""
    digest = hashlib.blake2b(s.encode(), digest_size=8).digest()
    return int.from_bytes(digest, "big") % ((1 << 31) - 1)


def shingles(text: str, k: int = SHINGLE) -> set[str]:
    """Текст - множество последовательностей из k слов."""
    words = normalize(text)
    if not words:
        return set()
    if len(words) < k:
        return {" ".join(words)}
    return {" ".join(words[i:i + k]) for i in range(len(words) - k + 1)}


def minhash(text: str) -> list[int]:
    return _mh.signature(stable_hash(s) for s in shingles(text)).tolist()


def similarity(a: list[int], b: list[int]) -> float:
    return MinHash.estimate(np.asarray(a, dtype=np.int64), np.asarray(b, dtype=np.int64))


def lsh_candidates(sig: list[int], others: dict[int, list[int]]) -> set[int]:
    lsh = LSH(BANDS, ROWS)
    for oid, osig in others.items():
        lsh.insert(oid, np.asarray(osig, dtype=np.int64))
    return lsh.query(np.asarray(sig, dtype=np.int64))


def sig_to_str(sig: list[int]) -> str:
    return ",".join(map(str, sig))


def sig_from_str(s: str) -> list[int]:
    return [int(x) for x in s.split(",")]