# Point Operations — Mathematics and Oral Guide

## Shared behavior

Each operation maps samples independently, accepts the Phase 2 canonical `uint8` grayscale/RGB array, uses `float64` for unsafe or fractional arithmetic, and returns a separate canonical array. Parameters accept finite Python and NumPy real scalars; booleans, complex/non-numeric values, NaN, infinity, and out-of-range values are rejected. RGB is processed per channel except grayscale conversion, which combines the channels.

## 1. Brightness adjustment

- **Official status:** retained Project 6 example, PDF p14.
- **Classification/reference:** **DERIVED FROM COURSE** — amplitude addition/scaling, Lecture 2 pp17,20.
- **Formula:** `s = r + b`, then shared clipping and half-up rounding.
- **Parameter:** intensity offset `b` in `[-255,255]`; positive brightens, negative darkens, zero is neutral.
- **Manual example:** `[0,100,250]+20=[20,120,270]`, clipped to `[20,120,255]`.

## 2. Contrast adjustment

- **Official status:** retained Project 6 example, p14.
- **Classification/reference:** **DERIVED FROM COURSE** — amplitude scaling, Lecture 2 p20; midpoint mapping is image-specific.
- **Formula:** `s = (r-127.5)c+127.5`, then final conversion.
- **Parameter:** factor `c` in `[0,4]`; 1 is neutral, 0 gives uniform 127.5 (rounded 128), above 1 increases contrast, and between 0 and 1 reduces it.
- **Manual example:** `[64,128,192]` with `c=2` gives `[0.5,128.5,256.5]`, then `[1,129,255]`.
- **Why 127.5:** it is the exact midpoint of inclusive range 0..255.

## 3. Negative

- **Official status:** retained Project 6 example, p14.
- **Classification/reference:** **DERIVED FROM COURSE** — amplitude reversal, Lecture 2 p21 and Tutorial 2 p1; 255 is image-specific.
- **Formula:** `s=255-r`; no parameter.
- **Manual example:** `[0,1,127,255] -> [255,254,128,0]`.
- Applying it twice restores the original: `255-(255-r)=r`.

## 4. RGB-to-grayscale

- **Official status:** retained Project 6 example, p14.
- **Classification/reference:** **REQUIRED ADDITIONAL KNOWLEDGE** — Lecture 1 p4 identifies brightness images but gives no RGB weights.
- **Formula:** `Y=0.299R+0.587G+0.114B`, then half-up rounding.
- **Parameters:** none; weights sum to one and require RGB channel order.
- **Manual primaries:** red gives `76.245 -> 76`; green `149.685 -> 150`; blue `29.07 -> 29`.
- **Manual mixed pixel:** `[10,20,30]` gives `2.99+11.74+3.42=18.15 -> 18`.
- Grayscale input is returned as an independent copy. This algorithm is distinct from Phase 2 file-mode normalization.

## 5. Gamma correction

- **Official status:** retained Project 6 example, p14.
- **Classification/reference:** **REQUIRED ADDITIONAL KNOWLEDGE** — Lecture 4 covers nonlinearity but not this image power law.
- **Formula:** `s=255(r/255)^gamma`.
- **Parameter:** `gamma` in `[0.1,10]`; 1 is identity, above 1 darkens intermediate values, below 1 brightens under this convention.
- **Manual gamma 2:** `r=128` gives `255(128/255)^2=64.25 -> 64`.
- **Manual gamma 0.5:** `r=64` gives `255 sqrt(64/255)=127.75 -> 128`.
- Endpoints 0 and 255 remain unchanged.

## 6. Binary threshold

- **Official status:** retained Project 6 example, p14.
- **Classification/reference:** **REQUIRED ADDITIONAL KNOWLEDGE** — no threshold algorithm is in the supplied course material.
- **Formula:** `s=255` if `r>=T`; otherwise `s=0`.
- **Parameter:** threshold `T` in `[0,255]`. Equality deliberately maps to 255.
- **Manual example:** `[99,100,101]`, `T=100` becomes `[0,255,255]`.
- RGB channels are compared independently; grayscale-then-threshold is an explicit two-operation chain.

## Limitations

Operations work in encoded 8-bit intensity space. They do not add color management, linear-light correction, automatic parameters, dithering, local adaptation, alpha processing, or GUI controls. Parameter limits are teaching decisions, not universal standards. No Phase 4 operation is present.

## Oral discussion questions and answers

1. **What makes an operation pointwise?** Output depends only on the same-position input sample(s). **بالمصري:** كل بكسل بيتحسب من نفسه، مش من الجيران.
2. **Why use `float64` for brightness?** Addition can exceed 255 or be fractional. **بالمصري:** عشان الحساب مايلفش في `uint8` ونحافظ على الكسور.
3. **What are brightness units?** Direct 8-bit intensity levels. **بالمصري:** كل وحدة درجة بكسل من 0 لـ255.
4. **Why clip brightness?** Canonical display intensities cannot leave 0..255. **بالمصري:** مفيش بكسل معروض أقل من صفر أو أكبر من 255.
5. **What is neutral contrast?** Factor 1. **بالمصري:** المعامل 1 مابيغيرش الصورة.
6. **Why 127.5?** It is the exact midpoint of 0 and 255. **بالمصري:** ده نص المجال بالظبط.
7. **What does contrast factor 0 do?** Every value becomes 128 after rounding. **بالمصري:** بيخلي الصورة رمادي متوسط.
8. **Why is negative `255-r`?** It reflects values across the 8-bit midpoint. **بالمصري:** الأسود يبقى أبيض والعكس.
9. **What happens after two negatives?** The original returns. **بالمصري:** عكس العكس بيرجع الأصل.
10. **Why unequal grayscale weights?** They estimate perceived luminance contribution and are additional image knowledge. **بالمصري:** العين مش بتحس بكل الألوان بنفس القوة.
11. **How is RGB order verified?** Pure red, green, blue yield 76, 150, 29. **بالمصري:** بنجرب الألوان الأساسية ونقارن بالأرقام المحسوبة.
12. **Does Pillow compute grayscale?** No; the weighted arithmetic is implemented here. **بالمصري:** لأ، المعادلة معمولة عندنا مش بدالة جاهزة.
13. **Why normalize gamma by 255?** The power law operates on 0..1. **بالمصري:** بنحوّل المجال لـ0..1 عشان نطبق الأس.
14. **Why does gamma above 1 darken?** A fraction in (0,1) decreases when raised to a larger exponent. **بالمصري:** الكسر بين صفر وواحد بيصغر مع الأس الأكبر.
15. **Why is gamma 1 identity?** `255(r/255)=r`. **بالمصري:** بترجع نفس قيمة البكسل.
16. **Where does threshold equality go?** To 255 because the rule is `>=`. **بالمصري:** القيمة اللي قد العتبة بتروح للأبيض.
17. **How is RGB thresholded?** Each channel independently. **بالمصري:** كل قناة لون بتتقارن لوحدها.
18. **Why reject boolean parameters?** Python treats them numerically, but their intent is ambiguous. **بالمصري:** رغم إنهم 1 و0 في بايثون، الإدخال مش واضح.
19. **Why validate first?** To enforce one reliable image contract. **بالمصري:** عشان كل الدوال تشتغل على صورة شكلها ونوعها مضمون.
20. **How is chaining separated?** Pure functions calculate; `ImageStateManager` owns sequence and undo. **بالمصري:** الدالة بتحسب بس والـmanager ماسك الخطوات والـundo.
