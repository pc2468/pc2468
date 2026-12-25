"""Draw a toy cosmic web with the 2D Zel'dovich approximation.

    python scripts/cosmic_web.py            # writes assets/cosmic-web.jpg

Mechanism: start from a uniform grid of particles, give each one a straight-line
push away from underdense regions, and count where they pile up.
    x(q) = q + psi(q),   psi_k = i k / k^2 * delta_k,   so  delta = -div(psi)

This is an illustration, not a simulation: it is 2D, has no shell-crossing
physics, and its amplitude is set by hand (RMS, below) instead of by sigma_8.
Same seed and same NumPy version give the same picture.
"""
from pathlib import Path

import numpy as np
from PIL import Image

SEED = 2468
N = 2048          # particles and mesh cells per side
BOX = 400.0       # comoving side length [Mpc/h]
GAMMA = 0.21      # shape parameter Omega_m h [h/Mpc]
NS = 0.965        # primordial spectral index
R_SMOOTH = 0.8    # Gaussian cut-off that delays shell crossing [Mpc/h]
RMS = 1.25        # rms of the linear density field (chosen by eye)
CROP = (1920, 640)  # output width, height [px]


def transfer_bbks(k):
    """BBKS CDM transfer function; k in h/Mpc, dimensionless result. [memory]
    Bardeen, Bond, Kaiser & Szalay 1986, ApJ 304, 15 (coefficients unchecked)."""
    q = np.maximum(k, 1e-8) / GAMMA
    poly = 1 + 3.89*q + (16.1*q)**2 + (5.46*q)**3 + (6.71*q)**4
    return np.log(1 + 2.34*q) / (2.34*q) * poly**-0.25


def displacement(rng):
    """Return the two components of psi [Mpc/h] on the N x N grid."""
    kx = 2*np.pi*np.fft.fftfreq(N, BOX/N)[:, None]
    ky = 2*np.pi*np.fft.rfftfreq(N, BOX/N)[None, :]
    k = np.hypot(kx, ky)
    # A 2D field with power P(k)/k has the same variance per ln k as 3D P(k),
    # up to a constant that RMS absorbs: k^2 (k P) ~ k^3 P.
    amp = np.sqrt(k * k**NS) * transfer_bbks(k) * np.exp(-0.5*(k*R_SMOOTH)**2)
    dk = np.fft.rfft2(rng.standard_normal((N, N))) * amp
    dk[0, 0] = 0
    dk *= RMS / np.fft.irfft2(dk, s=(N, N)).std()
    k2 = np.where(k == 0, 1, k**2)
    return [np.fft.irfft2(1j*q*dk/k2, s=(N, N)) for q in (kx, ky)]


def deposit(psi):
    """Cloud-in-cell count of the displaced particles; mean value is 1."""
    grid = np.arange(N)
    x = grid[:, None] + psi[0]*N/BOX
    y = grid[None, :] + psi[1]*N/BOX
    ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - ix, y - iy
    rho = np.zeros(N*N)
    for dx, wx in ((0, 1-fx), (1, fx)):
        for dy, wy in ((0, 1-fy), (1, fy)):
            cell = ((ix+dx) % N)*N + (iy+dy) % N
            rho += np.bincount(cell.ravel(), (wx*wy).ravel(), N*N)
    return rho.reshape(N, N)


def colour(rho):
    """Map log density to ink -> slate blue -> amber -> cream."""
    v = np.log10(rho + 0.08)
    lo, hi = np.percentile(v, [2, 99.8])
    v = np.clip((v - lo)/(hi - lo), 0, 1)**1.25
    stops = [0, .3, .58, .82, 1]
    rgb = np.array([[11, 14, 20], [31, 48, 72], [104, 116, 136],
                    [226, 165, 92], [255, 244, 222]])
    return np.stack([np.interp(v, stops, rgb[:, c]) for c in range(3)], -1)


def main():
    rho = deposit(displacement(np.random.default_rng(SEED)))
    assert abs(rho.mean() - 1) < 1e-9, "mass is not conserved"
    w, h = CROP
    img = Image.fromarray(colour(rho)[:h, :w].astype(np.uint8))
    out = Path(__file__).parents[1] / "assets" / "cosmic-web.jpg"
    out.parent.mkdir(exist_ok=True)
    img.save(out, quality=88, optimize=True)
    print(f"{out}  numpy {np.__version__}  seed {SEED}")


if __name__ == "__main__":
    main()
