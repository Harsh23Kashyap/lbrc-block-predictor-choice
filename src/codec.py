"""LBRC (arXiv 2606.05389v2, Section III-B) reimplemented in NumPy, a per-patch PCA
residual coder standing in for GAE, and an LBRC variant with per-block predictor choice."""
import lzma

import numpy as np

FILTERS = [{"id": lzma.FILTER_LZMA2, "preset": 6}]
BLOCK = 16
PATCH = 4
KEEP = 2  # Fourier modes |k| < KEEP kept per axis by the base reconstruction (3 per axis)


def gaussian_field(seed, n=64, slope=-11.0 / 3.0):
    """Unit-variance Gaussian random field with power spectrum |k|^slope, float32."""
    rng = np.random.default_rng(seed)
    white = rng.standard_normal((n, n, n))
    k = np.fft.fftfreq(n) * n
    kk = np.sqrt(k[:, None, None] ** 2 + k[None, :, None] ** 2 + k[None, None, :] ** 2)
    kk[0, 0, 0] = 1.0
    amp = kk ** (slope / 2.0)
    amp[0, 0, 0] = 0.0
    f = np.real(np.fft.ifftn(np.fft.fftn(white) * amp))
    f = (f - f.mean()) / f.std()
    return f.astype(np.float32)


def base_reconstruction(x):
    """Training-free base: keep the lowest Fourier modes. Cost: one float32 per kept real dof."""
    n = x.shape[0]
    spec = np.fft.fftn(x.astype(np.float64))
    k = np.abs(np.fft.fftfreq(n) * n)
    mask = (k[:, None, None] < KEEP) & (k[None, :, None] < KEEP) & (k[None, None, :] < KEEP)
    base = np.real(np.fft.ifftn(spec * mask))
    cost_bytes = int(mask.sum()) * 4
    return base, cost_bytes


def blocks(n=64):
    for i in range(0, n, BLOCK):
        for j in range(0, n, BLOCK):
            for k in range(0, n, BLOCK):
                yield (slice(i, i + BLOCK), slice(j, j + BLOCK), slice(k, k + BLOCK))


def nrmse(x, xhat):
    x = np.asarray(x, np.float64)
    rng = float(x.max() - x.min())
    return float(np.linalg.norm(x - xhat) / (np.sqrt(x.size) * rng))


def lorenzo_residual(q):
    p = np.pad(q, ((1, 0), (1, 0), (1, 0)))
    pred = (p[:-1, 1:, 1:] + p[1:, :-1, 1:] + p[1:, 1:, :-1]
            - p[:-1, :-1, 1:] - p[:-1, 1:, :-1] - p[1:, :-1, :-1] + p[:-1, :-1, :-1])
    return q - pred


def lorenzo_inverse(d):
    P = np.zeros(tuple(s + 1 for s in d.shape), np.int64)
    for t in range(d.shape[0]):
        for h in range(d.shape[1]):
            for w in range(d.shape[2]):
                pred = (P[t, h + 1, w + 1] + P[t + 1, h, w + 1] + P[t + 1, h + 1, w]
                        - P[t, h, w + 1] - P[t, h + 1, w] - P[t + 1, h, w] + P[t, h, w])
                P[t + 1, h + 1, w + 1] = d[t, h, w] + pred
    return P[1:, 1:, 1:]


def zigzag(d):
    d = d.astype(np.int64)
    return np.where(d >= 0, 2 * d, -2 * d - 1).astype(np.uint64)


def unzigzag(z):
    z = z.astype(np.int64)
    return np.where(z % 2 == 0, z // 2, -(z + 1) // 2)


def bitplane_pack(z):
    """Concatenate bit planes, most significant first, then LZMA2 raw. Returns (bytes, planes)."""
    planes = int(z.max()).bit_length() if z.size and z.max() > 0 else 0
    flat = z.ravel()
    parts = [np.packbits(((flat >> np.uint64(b)) & np.uint64(1)).astype(np.uint8)).tobytes()
             for b in range(planes - 1, -1, -1)]
    return lzma.compress(b"".join(parts), format=lzma.FORMAT_RAW, filters=FILTERS), planes


def bitplane_unpack(blob, planes, size):
    raw = lzma.decompress(blob, format=lzma.FORMAT_RAW, filters=FILTERS)
    step = (size + 7) // 8
    z = np.zeros(size, np.uint64)
    for idx, b in enumerate(range(planes - 1, -1, -1)):
        bits = np.unpackbits(np.frombuffer(raw[idx * step:(idx + 1) * step], np.uint8))[:size]
        z |= bits.astype(np.uint64) << np.uint64(b)
    return z


def search_step(err_of_step, tau, start):
    """Largest step with err <= tau, by bisection in log space (Eq. 5)."""
    lo, hi = start / 64.0, start * 64.0
    while err_of_step(lo) > tau:
        lo /= 4.0
    for _ in range(40):
        mid = np.sqrt(lo * hi)
        if err_of_step(mid) <= tau:
            lo = mid
        else:
            hi = mid
    return float(np.float32(lo)) if err_of_step(float(np.float32(lo))) <= tau else lo


HEADER = 5  # float32 step plus one byte for the plane count


def encode_scalar(x, base, tau, predictor):
    """predictor: 'lorenzo', 'identity' or 'select'. Returns (bytes, achieved nrmse, info)."""
    u = x.astype(np.float64) - base
    rng = float(x.max() - x.min())
    err = lambda s: nrmse(x, base + np.round(u / s) * s)
    step = search_step(err, tau, tau * rng * np.sqrt(12.0))
    q = np.round(u / step).astype(np.int64)
    achieved = err(step)
    options = {}
    if predictor in ("lorenzo", "select"):
        options["lorenzo"] = len(bitplane_pack(zigzag(lorenzo_residual(q)))[0])
    if predictor in ("identity", "select"):
        options["identity"] = len(bitplane_pack(zigzag(q))[0])
    choice = min(options, key=options.get)
    flag = 1 if predictor == "select" else 0
    return options[choice] + HEADER + flag, achieved, {"choice": choice, "step": step}


def pca_basis(residual):
    """Orthonormal basis of 4x4x4 residual patches over the whole field (eigvecs of the covariance)."""
    pt = to_patches(residual)
    _, vecs = np.linalg.eigh(pt.T @ pt)
    return vecs[:, ::-1]


def to_patches(a):
    n0, n1, n2 = (s // PATCH for s in a.shape)
    return (a.reshape(n0, PATCH, n1, PATCH, n2, PATCH).transpose(0, 2, 4, 1, 3, 5)
            .reshape(-1, PATCH ** 3))


def from_patches(p, shape):
    n0, n1, n2 = (s // PATCH for s in shape)
    return (p.reshape(n0, n1, n2, PATCH, PATCH, PATCH).transpose(0, 3, 1, 4, 2, 5).reshape(shape))


def encode_pca(x, base, tau, basis):
    """GAE stand-in: project residual patches on the field PCA basis, quantize coefficients
    uniformly (orthonormal, so coefficient error equals data error), same entropy backend."""
    u = x.astype(np.float64) - base
    rng = float(x.max() - x.min())
    coef = to_patches(u) @ basis
    err = lambda s: nrmse(x, base + from_patches((np.round(coef / s) * s) @ basis.T, x.shape))
    step = search_step(err, tau, tau * rng * np.sqrt(12.0))
    qc = np.round(coef / step).astype(np.int64)
    blob, _ = bitplane_pack(zigzag(qc.T))
    return len(blob) + HEADER, err(step), {"step": step}


def compress_field(x, tau, method):
    """Total bytes and per-block achieved NRMSE for one field. Base and basis costs included."""
    base, base_bytes = base_reconstruction(x)
    total = base_bytes
    per_block = []
    basis = None
    if method == "pca":
        basis = pca_basis(x.astype(np.float64) - base)
        total += basis.size * 4
    for sl in blocks(x.shape[0]):
        if method == "pca":
            nb, e, info = encode_pca(x[sl], base[sl], tau, basis)
        else:
            nb, e, info = encode_scalar(x[sl], base[sl], tau, method)
        total += nb
        per_block.append({"bytes": nb, "nrmse": e, **{k: v for k, v in info.items() if k == "choice"}})
    return {"bytes": total, "cr": x.nbytes / total, "max_block_nrmse": max(b["nrmse"] for b in per_block),
            "blocks": per_block}
