# Image Representation Contract

## Canonical representation

A grayscale image is a NumPy `uint8` array shaped `(height, width)`. An RGB image is a `uint8` array shaped `(height, width, 3)`, with channels ordered red, green, blue. Intensities are integers from 0 through 255. Coordinates use `(x, y)` in user-facing language, but array access is `image[y, x]`: row `y` first, column `x` second. The origin is the top-left; `x` increases right and `y` increases down.

Example grayscale signal with height 2 and width 3:

```text
G = [[  0,  64, 255],
     [ 12, 128, 240]]

G[1, 2] = 240, so pixel (x=2, y=1) has amplitude 240.
```

Example RGB signal with height 1 and width 2:

```text
C = [[[255, 0, 0], [0, 128, 255]]]

C[0, 0] is red; C[0, 1] has R=0, G=128, B=255.
```

## Signal interpretation and academic classification

- **Direct course concept:** a digital signal is discrete in its independent variable and quantized in amplitude. A grayscale image extends this to two spatial sample indices, so `G[y,x]` is a two-dimensional discrete signal.
- **Derived course concept:** pixel intensity corresponds to signal amplitude, and a two-dimensional image operation applies DSP reasoning over horizontal and vertical sample positions.
- **Additional image knowledge:** array row/column ordering, top-left origin, RGB channel order, alpha compositing, palette modes, image file formats, and Pillow modes.

An RGB camera/display model needs three amplitudes at each sample position because red, green, and blue primaries jointly represent color. Eight bits provide `2^8 = 256` quantization levels, numbered 0 to 255. Quantization maps a continuous or higher-precision amplitude to one of these finite values.

## Ownership and precision

Loaded original and current arrays are separate copies. Public state properties and returned results are also copies, preventing callers from mutating internal state accidentally. Processing modules must treat their input as read-only and return a new array.

Calculations that can become negative, fractional, or larger than 255 use `float64` (or a specifically justified signed/complex type). Arithmetic directly in `uint8` can wrap: mathematically `250 + 10 = 260`, but 8-bit unsigned arithmetic may wrap to 4. Therefore conversion occurs only at the final image boundary.

## Final conversion policy

`to_uint8` performs these steps in order:

1. Require a real numeric NumPy array with a supported image shape.
2. Copy to `float64` and reject NaN or infinity.
3. Clip below 0 to 0 and above 255 to 255.
4. Round half upward with `floor(value + 0.5)`.
5. Convert to `uint8`.

Manual example:

```text
input:   [-10, 0, 0.49, 0.50, 254.49, 254.50, 255, 300]
clipped: [  0, 0, 0.49, 0.50, 254.49, 254.50, 255, 255]
rounded: [  0, 0, 0,    1,    254,    255,    255, 255]
```

This utility is not for Fourier coefficients or signed intermediate filter responses; those must remain complex or signed until a later, mathematically defined visualization/output step.

## File normalization policy

PNG, JPEG/JPG, and BMP are accepted. `L` stays grayscale and `RGB` stays RGB. RGBA is explicitly alpha-composited on white using `round((RGB*alpha + 255*(255-alpha))/255)`. A palette image is expanded to RGB; a transparent palette is expanded to RGBA then composited on white. One-bit mode is expanded to grayscale values 0/255. High-bit-depth and other modes are rejected rather than silently reduced.

These are file-decoding normalization rules, not the future user-visible grayscale algorithm. Pillow may decode/encode and normalize file modes only; it may not implement required processing operations.

PNG and BMP are used for exact round trips. JPEG uses lossy compression, so it is supported for practical I/O but decoded pixels are not expected to equal the source exactly.

## Errors and limits

Empty paths, missing files, corrupt files, unsupported extensions/modes, malformed shapes, non-`uint8` canonical images, and non-finite conversions raise clear exceptions. Saving requires an existing directory. Existing output needs explicit `overwrite=True`; the loaded source path cannot be overwritten by `ImageStateManager`, even with that flag.

Undo stores at most 10 prior images by default. This offers a useful demonstration history while bounding memory to approximately ten times the current image size (plus original/current arrays). Loading a new image clears history and metadata from the old session. Reset is itself undoable.

## Oral discussion questions and answers

1. **Why is grayscale two-dimensional?** Each spatial sample has one amplitude, indexed by row and column. **بالمصري:** كل بكسل ليه قيمة واحدة ومكانه بيتحدد بصف وعمود.
2. **Why does RGB need three channels?** Each pixel stores red, green, and blue component amplitudes. **بالمصري:** كل بكسل فيه 3 قيم: أحمر وأخضر وأزرق.
3. **What does `(H,W,3)` mean?** Height rows, width columns, then three channels. **بالمصري:** عدد الصفوف، عدد الأعمدة، وبعدها قنوات اللون التلاتة.
4. **How is pixel `(x,y)` accessed?** As `image[y,x]`, because arrays index row before column. **بالمصري:** بندخل `y` الأول لأنه الصف، وبعده `x` لأنه العمود.
5. **What is intensity?** The quantized signal amplitude at a pixel/channel. **بالمصري:** هي قيمة سعة الإشارة المتكممة عند البكسل.
6. **Why 0 through 255?** Eight bits encode 256 distinct unsigned levels. **بالمصري:** 8 بت بيدّونا 256 مستوى من صفر لـ255.
7. **Why not calculate in uint8?** Negative and large results can wrap and become wrong. **بالمصري:** الحساب ممكن يلف حوالين المجال ويطلع رقم غلط زي 260 تبقى 4.
8. **Why float64?** It safely preserves fractional and wide intermediate values for these educational operations. **بالمصري:** بيحافظ على الكسور والقيم الكبيرة أثناء الحساب.
9. **Why clip before casting?** Direct casting can wrap rather than saturate. **بالمصري:** القص بيمنع القيم من إنها تلف لما تتحول لـ`uint8`.
10. **What is the rounding rule?** Half upward: 0.5 becomes 1 and 254.5 becomes 255. **بالمصري:** النص بنقربه لفوق.
11. **Why reject NaN and infinity?** They are not valid display intensities and hide failed mathematics. **بالمصري:** دي مش قيم بكسل صحيحة وغالباً معناها إن الحساب فيه مشكلة.
12. **Why copy arrays?** To keep original/current/history independent and prevent accidental mutation. **بالمصري:** عشان تعديل نسخة ما يبوظش الأصل أو الـundo.
13. **What happens to RGBA?** It is explicitly composited on a white background. **بالمصري:** الشفافية بتتركب بوضوح على خلفية بيضا.
14. **Is palette expansion a grayscale operation?** No; it only decodes stored color indices into canonical RGB pixels. **بالمصري:** لأ، ده فك صيغة الملف مش تحويل الصورة لرمادي.
15. **Why can JPEG differ after saving?** JPEG deliberately discards information to compress data. **بالمصري:** JPEG ضغطه بفقد فممكن قيم البكسلات تتغير.
16. **Why bound undo history?** Images consume substantial memory; ten states give useful undo with a predictable bound. **بالمصري:** الصور حجمها كبير، فـ10 خطوات توازن بين الـundo والذاكرة.
17. **Why validate before updating state?** A bad result must not replace the last good image or alter history. **بالمصري:** النتيجة الغلط ماينفعش تمسح آخر صورة سليمة.
18. **Why are Fourier values outside this contract?** Coefficients are complex mathematical data, not display intensities. **بالمصري:** معاملات فورييه أعداد مركبة، مش بكسلات من صفر لـ255.
