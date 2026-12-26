"""Streaming, single-channel sample-rate conversion for WASAPI capture.

Independent NumPy implementation using the filter design of SpeexDSP Q5
(https://github.com/xiph/speexdsp/blob/master/libspeexdsp/resample.c).
The Kaiser window is evaluated analytically and ordinary audio rates use
exact rational phases. No C code, coefficient tables or DLL are bundled.
"""

from functools import lru_cache
from math import gcd

import numpy as np


@lru_cache(maxsize=8)
def _filters(down, up):
    # Q5 uses a Kaiser window (beta 10), 80 base taps and 92.2% of
    # destination Nyquist when downsampling. Scale length with decimation.
    taps = (max(80, 80 * down // up) + 7) // 8 * 8
    cutoff = .922 * up / down if down > up else .940
    # Limit table size for unusual hardware rates with a large denominator.
    phases = min(up, 512)
    offsets = np.arange(phases + (phases < up)) / phases
    x = np.arange(taps) - taps // 2 + 1 - offsets[:, None]
    window = np.i0(10 * np.sqrt(np.maximum(0, 1 - (2 * x / taps) ** 2))) / np.i0(10)
    bank = window * cutoff * np.sinc(cutoff * x)
    bank /= bank.sum(axis=1, keepdims=True)
    return bank.astype(np.float32)


class StreamingResampler:
    """One independent sample clock and FIR delay line per active source."""

    def __init__(self, input_rate, output_rate):
        if min(input_rate, output_rate) <= 0:
            raise ValueError("Sample rates must be positive")
        divisor = gcd(input_rate, output_rate)
        self.input_rate = input_rate
        self._down = input_rate // divisor
        self._up = output_rate // divisor
        self._next = 0
        if self._up != self._down:
            self._bank = _filters(self._down, self._up)
            self._tail = np.zeros(self._bank.shape[1] - 1, dtype=np.float32)

    def process(self, samples):
        samples = np.asarray(samples, dtype=np.float32)
        if not samples.size or self._down == self._up:
            return samples

        # Coordinates are integer multiples of 1/up of an input sample.
        # The residual carries across calls, including very short packets.
        pcm = np.concatenate((self._tail, samples))
        self._tail[:] = pcm[-self._tail.size:]
        frames = np.lib.stride_tricks.sliding_window_view(pcm, self._bank.shape[1])
        limit = len(samples) * self._up
        if self._up == 1:  # 48/96/192 kHz -> 16 kHz needs just one filter.
            chosen = frames[self._next::self._down]
            self._next += len(chosen) * self._down - limit
            return np.einsum("ij,j->i", chosen, self._bank[0])

        positions = np.arange(self._next, limit, self._down, dtype=np.int64)
        self._next += len(positions) * self._down - limit
        indices, phases = np.divmod(positions, self._up)
        if len(self._bank) == self._up:
            filters = self._bank[phases]
        else:
            # Interpolate coefficients only for uncommon nonstandard rates.
            lower, weight = np.divmod(phases * (len(self._bank) - 1), self._up)
            weight = (weight / self._up).astype(np.float32)[:, None]
            filters = (1 - weight) * self._bank[lower] + weight * self._bank[lower + 1]
        return np.einsum("ij,ij->i", frames[indices], filters)
