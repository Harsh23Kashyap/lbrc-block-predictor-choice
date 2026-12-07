"""Field families used by every runner. Fixed before the seal."""
import numpy as np

import codec

SMOOTH_SLOPE = -6.0
NOISE_AMPLITUDE = 0.3
TAUS = (1e-4, 1e-5, 1e-6)
DEV_SEEDS = (1000, 1001)


def smooth(seed):
    return codec.gaussian_field(seed, slope=SMOOTH_SLOPE)


def white(seed):
    return codec.gaussian_field(seed, slope=0.0)


def mixed(seed):
    """Smooth field plus white noise on the half of the volume with first index < n/2."""
    x = codec.gaussian_field(seed, slope=SMOOTH_SLOPE).astype(np.float64)
    noise = np.random.default_rng(seed + 500000).standard_normal(x.shape)
    x[: x.shape[0] // 2] += NOISE_AMPLITUDE * noise[: x.shape[0] // 2]
    return x.astype(np.float32)


def noisy_block_mask(n=64):
    """True for blocks inside the noisy half of a mixed field, in codec.blocks order."""
    return [sl[0].start < n // 2 for sl in codec.blocks(n)]


FAMILIES = {"smooth": smooth, "white": white, "mixed": mixed}
