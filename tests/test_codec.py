import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import codec  # noqa: E402


def test_lorenzo_roundtrip():
    q = np.random.default_rng(0).integers(-50, 50, (6, 5, 7))
    assert np.array_equal(codec.lorenzo_inverse(codec.lorenzo_residual(q)), q)


def test_lorenzo_zero_on_trilinear_polynomial():
    t, h, w = np.meshgrid(np.arange(8), np.arange(8), np.arange(8), indexing="ij")
    q = 3 + 2 * t - h + 5 * w + t * h
    d = codec.lorenzo_residual(q)
    assert np.all(d[1:, 1:, 1:] == 0)


def test_zigzag_roundtrip():
    d = np.array([0, -1, 1, -2, 2, -1000, 999])
    assert list(codec.zigzag(d)) == [0, 1, 2, 3, 4, 1999, 1998]
    assert np.array_equal(codec.unzigzag(codec.zigzag(d)), d)


def test_bitplane_roundtrip():
    z = codec.zigzag(np.random.default_rng(1).integers(-300, 300, 4096))
    blob, planes = codec.bitplane_pack(z)
    assert np.array_equal(codec.bitplane_unpack(blob, planes, z.size), z)


def test_patches_roundtrip_and_basis_orthonormal():
    a = np.random.default_rng(2).standard_normal((16, 16, 16))
    assert np.allclose(codec.from_patches(codec.to_patches(a), a.shape), a)
    b = codec.pca_basis(a)
    assert np.allclose(b.T @ b, np.eye(64), atol=1e-10)


def test_every_block_meets_target():
    x = codec.gaussian_field(7, n=32)
    for method in ("lorenzo", "identity", "select", "pca"):
        out = codec.compress_field(x, 1e-5, method)
        assert out["max_block_nrmse"] <= 1e-5, method


def test_select_never_worse_than_lorenzo_by_more_than_flags():
    x = codec.gaussian_field(8, n=32, slope=0.0)
    lor = codec.compress_field(x, 1e-5, "lorenzo")["bytes"]
    sel = codec.compress_field(x, 1e-5, "select")["bytes"]
    assert sel <= lor + 8
