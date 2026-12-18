from app.minhash_core import (shingles, minhash, similarity, lsh_candidates,
                         sig_to_str, sig_from_str, NUM_PERM)

A = "Быстрая коричневая лиса прыгает через ленивую собаку и убегает в лес до самого вечера"
B = "Быстрая коричневая лиса прыгает через ленивую собаку и убегает в лес до самого утра"
C = "Совершенно другой текст про программирование на языке Python и веб разработку на FastAPI"


def test_shingles_basic():
    assert shingles("один два три четыре") == {"один два три", "два три четыре"}


def test_shingles_empty():
    assert shingles("") == set()


def test_identical_texts_have_similarity_one():
    assert similarity(minhash(A), minhash(A)) == 1.0


def test_similar_more_than_different():
    assert similarity(minhash(A), minhash(B)) > similarity(minhash(A), minhash(C))


def test_signature_roundtrip():
    sig = minhash(A)
    assert len(sig) == NUM_PERM
    assert sig_from_str(sig_to_str(sig)) == sig


def test_lsh_finds_similar_and_skips_different():
    found = lsh_candidates(minhash(A), {1: minhash(B), 2: minhash(C)})
    assert 1 in found
    assert 2 not in found
