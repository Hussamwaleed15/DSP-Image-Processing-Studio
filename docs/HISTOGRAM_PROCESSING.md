# Phase 5 Histogram Processing

## Scope and academic classification

Project 6 page 15 explicitly requires histogram generation/display, histogram equalization, and contrast stretching. The assignment is the authority for retaining these operations. The DSP lectures do not teach intensity-frequency counting or CDF equalization, so those are **REQUIRED ADDITIONAL KNOWLEDGE**. Contrast stretching is **DERIVED FROM COURSE** amplitude scaling, with image-specific minimum/maximum normalization added explicitly.

Phase 5 is intentionally grayscale-first. Every mathematical function accepts only a nonempty canonical `uint8` array shaped `(H,W)`. RGB, empty, malformed, non-array, and non-`uint8` inputs are rejected. Inputs are never mutated and image outputs use independent storage.

## Histogram

For intensity level `k` from 0 through 255,

`h(k) = number of pixels whose intensity equals k`.

For an `H×W` image, `N=HW` and `sum(h(k))=N`. A normalized probability distribution would be `p(k)=h(k)/N`; the implemented histogram contains integer counts, not probabilities. `compute_histogram` explicitly visits each pixel and increments one of 256 `int64` bins. It does not use ready-made histogram helpers. Time is `O(N+256)` including allocation and space is `O(256)`.

Manual example:

```text
[[  0,   0, 100],
 [100, 200, 255]]
```

The nonzero counts are `h(0)=2`, `h(100)=2`, `h(200)=1`, and `h(255)=1`; all other bins are zero and the total is 6.

## CDF and histogram equalization

The cumulative distribution is

`CDF(k) = sum(h(j)) for j=0..k`.

`CDF_min` is the first strictly positive cumulative count. For a nonconstant image,

`LUT(k) = clip(round_half_up(255(CDF(k)-CDF_min)/(N-CDF_min)), 0, 255)`.

The CDF is nondecreasing, so the lookup table is nondecreasing. The implementation calculates the histogram, CDF, lookup table, and output mapping explicitly. A constant image has `N-CDF_min=0`, so it returns an independent unchanged copy rather than dividing by zero.

For the six-pixel example, `CDF_min=2`: intensity 0 maps to 0; 100 maps from 127.5 to 128; 200 maps from 191.25 to 191; and 255 maps to 255. The output is:

```text
[[  0,   0, 128],
 [128, 191, 255]]
```

Equalization does not guarantee a perfectly uniform discrete histogram. A single input level maps as one group, pixel counts are indivisible integers, and an image may contain fewer pixels or occupied levels than the 256 possible output levels.

## Contrast stretching

For a nonconstant image with extrema `r_min` and `r_max`,

`s = round_half_up(255(r-r_min)/(r_max-r_min))`.

The minimum maps to 0 and maximum to 255. The implementation determines both extrema explicitly. It uses exact nonnegative rational half-up rounding, which prevents binary floating-point from representing an exact value such as 127.5 as 127.499999. A constant image returns an independent unchanged copy.

Manual example:

```text
input                 output
[[ 50, 100, 150],     [[  0, 128, 255],
 [ 75, 125, 150]]      [ 64, 191, 255]]
```

Both transforms run in `O(N+256)` time and require `O(N+256)` output/lookup storage. Stretching uses only the current extrema and can amplify noise; equalization can overemphasize sparse levels and cannot choose semantic regions.

## Visualization

`ui/histogram_view.py` receives precomputed 256-bin integer arrays. Matplotlib draws bars only; it never calculates counts and never calls `plt.hist`. The view supports a single histogram and side-by-side original/processed comparison. The mathematical module has no Tkinter or Matplotlib dependency.

## Oral-exam explanations

**English:** A histogram counts how many pixels have each intensity. Equalization uses the cumulative counts to make occupied levels span more of 0–255. Contrast stretching linearly maps the observed minimum and maximum to the display endpoints. These mappings improve global contrast but do not understand image content.

**بالمصري:** الـhistogram بيعد كام pixel عند كل درجة إضاءة من 0 لـ255. الـequalization بيستخدم التجميع التراكمي CDF عشان يوزع الدرجات المستخدمة على مدى أوسع. الـcontrast stretching بيمد أقل قيمة للصفر وأكبر قيمة لـ255. الصورتين الثابتة بنرجع منها نسخة مستقلة زي ما هي عشان مفيش مدى نقسم عليه.

## Likely questions

1. **Why 256 bins?** A `uint8` grayscale pixel has exactly 256 possible values.
2. **Histogram or probability distribution?** Counts are `h(k)`; dividing by `N` gives probabilities.
3. **Why subtract CDF-min?** It maps the first occupied level to zero and uses the available output range.
4. **Why is the result not perfectly uniform?** Discrete input groups cannot be split between output levels.
5. **Why preserve constant images?** Their dynamic range and equalization denominator are zero; unchanged-copy behavior is deterministic and avoids division by zero.
6. **Why reject RGB?** The approved Phase 5 scope is grayscale-first; per-channel color processing needs a separate color-policy review.
7. **Why exact half-up arithmetic in stretching?** It guarantees documented tie behavior without binary floating-point drift.
8. **Where is Matplotlib used?** Only in the visualization layer after counts have already been computed.
