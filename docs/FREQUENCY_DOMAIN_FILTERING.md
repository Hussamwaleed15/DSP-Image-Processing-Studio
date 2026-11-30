# Phase 7 Frequency-Domain Filtering

## Academic classification

The project specification directly requires low-pass and high-pass filtering in the frequency domain. Frequency-domain multiplication follows from the course's linear-systems and convolution foundations, so that relationship is **derived from course knowledge**. Centered radial coordinates, ideal circular masks, conjugate-symmetry preservation, ringing, and signed high-pass display are **required additional knowledge**. Z-transform coverage is not presented as explicit DFT/FFT coverage.

## Mathematics

For an image `f[y,x]`, Phase 6 computes the direct separable DFT `F[u,v]`. Filtering is pointwise multiplication:

`G[u,v] = F[u,v] H[u,v]`.

By the convolution theorem this corresponds to convolution with the inverse transform of `H` in the spatial domain. Phase 7 keeps the full complex coefficient, so phase is preserved whenever a coefficient is retained.

Masks use centered display coordinates. For shape `H x W`, the center is `(floor(H/2), floor(W/2))` and

`D(r,c) = sqrt((r-floor(H/2))^2 + (c-floor(W/2))^2)`.

The ideal low-pass mask is `1` when `D <= cutoff` and `0` otherwise. The boundary is inclusive. The ideal high-pass mask is exactly `1 - low_mask`; therefore the boundary belongs to the low-pass mask and the two masks are exact complements. Cutoff zero keeps only DC in low-pass and removes only DC in high-pass. The largest permitted cutoff is the distance from the center to the farthest corner, at which low-pass is all ones.

The DFT is stored unshifted with DC at `[0,0]`, while masks are centered for human inspection. During multiplication, coefficient `[u,v]` uses mask index `[(u+floor(H/2)) mod H, (v+floor(W/2)) mod W]`.

## Reconstruction and output policy

The filtered complex spectrum is inverted with the approved direct separable IDFT. `reconstructed_real` rejects a material imaginary residual and returns signed `float64` values without clipping. This is the canonical mathematical result for both filters.

Low-pass output may subsequently use the already approved `reconstruct_uint8` policy where a displayable image is required. High-pass values are signed and must not be silently clipped. `signed_frequency_display` is visualization only: zero maps to 128, the largest absolute magnitude maps symmetrically with scale 127, and the returned display is `uint8`. The signed float result remains authoritative.

## Manually verifiable cases

- A constant `3x5` image with value 17 has only DC. Low-pass cutoff 0 reconstructs 17 everywhere; complementary high-pass reconstructs zero.
- A spatial impulse at `[0,0]` has unit spectrum. Filtering it produces a filtered spectrum numerically equal to the corresponding unshifted mask.
- For any cutoff, complementary filtered spectra sum to the original spectrum and their inverse results sum to the original image within floating-point tolerance.
- For a `3x5` mask with cutoff 1, the centered low-pass entries form a five-sample plus sign around `(1,2)`.

## Complexity and limitations

Mask construction and multiplication each take `O(HW)` time and `O(HW)` output storage. The approved direct separable transform dominates at `O(HW^2 + WH^2)` time and `O(HW)` working/output storage. Abrupt ideal cutoffs can produce ringing in the spatial domain. No Butterworth, Gaussian, FFT, RGB policy, or later-phase operation is included.

