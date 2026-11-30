# Phase 8 Geometric Transformations

## Academic classification

Translation, scaling, rotation, nearest-neighbor interpolation, bilinear interpolation, aliasing, and anti-aliasing are directly required project functionality. Inverse mapping and homogeneous-coordinate composition are derived mathematical tools used to implement the requirement without destination holes. Pixel-center sampling, fit-canvas bounds, interpolation border policy, and prefilter selection are required additional knowledge explained here before use.

## Coordinates and inverse mapping

Arrays use `(row=y, column=x)`, with `x` increasing right and `y` increasing down. Translation follows `x'=x+tx`, `y'=y+ty`. Scaling uses positive `sx,sy`. Rotation angles are visually counter-clockwise and operate about `((W-1)/2,(H-1)/2)`. Every destination pixel is mapped backward to a source coordinate, preventing holes.

Translation keeps the original canvas. Scaling uses output dimensions `max(1,floor(N*s+0.5))`. Rotation supports `same` and `fit`; fit dimensions are `ceil(|W cos θ|+|H sin θ|)` by `ceil(|H cos θ|+|W sin θ|)`. Right-angle sine/cosine values are made exact.

## Interpolation and borders

Nearest neighbor uses half-up index selection `floor(q+0.5)`. Bilinear interpolation uses the four samples around `(x,y)` with weights `(1-fx)(1-fy)`, `fx(1-fy)`, `(1-fx)fy`, and `fx fy`. Samples beyond the source use the caller's fill value (zero by default). Grayscale accepts one fill scalar; RGB accepts one scalar or three components. The final canonical output is clipped and half-up rounded to `uint8` only after interpolation.

Scaling uses pixel-center mapping `source=(destination+0.5)/scale-0.5`. This makes scale 1 an exact identity and distributes samples symmetrically.

## Aliasing and anti-aliasing

Downsampling discards spatial samples. Frequencies above the reduced Nyquist limit fold into lower frequencies, producing aliasing. With `antialias=True`, downscaling first reuses the approved from-scratch Gaussian low-pass filter. The educational policy uses `sigma=max(0.5,0.5/min(sx,sy))` and an odd kernel approximating six sigma, capped at the approved size 15. The existing zero-padding policy remains unchanged. A checkerboard test objectively verifies that the filtered result has lower standard deviation than unfiltered nearest downsampling.

## Manually verifiable examples

- Translating `[[1,2,3],[4,5,6]]` by `(1,1)` with fill 9 yields `[[9,9,9],[9,1,2]]`.
- Scaling `[[1,2],[3,4]]` by 2 with nearest neighbor repeats every sample into a 2-by-2 block.
- A 90-degree fit-canvas rotation of `[[1,2,3],[4,5,6]]` yields `[[3,6],[2,5],[1,4]]`.
- At source `(0.25,0.25)` in `[[0,100],[200,255]]`, bilinear interpolation gives 72.1875 and canonical rounding gives 72.

## Complexity

Each transformation visits every output pixel. Nearest interpolation is `O(H_out W_out)` time; bilinear has the same asymptotic cost with four samples. Output storage is `O(H_out W_out C)`. Anti-aliasing additionally incurs the approved spatial convolution cost before resampling.
