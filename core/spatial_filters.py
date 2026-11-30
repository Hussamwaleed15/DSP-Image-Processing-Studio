"""From-scratch spatial filtering for the Phase 4 undergraduate baseline."""
from __future__ import annotations
from numbers import Real
import numpy as np
from core.image_manager import to_uint8, validate_image_array

def _kernel(kernel):
    if not isinstance(kernel, np.ndarray): raise TypeError("Kernel must be a NumPy array.")
    if kernel.dtype.kind not in "iuf": raise TypeError("Kernel must be a real, non-boolean numeric array.")
    if kernel.ndim != 2 or min(kernel.shape) <= 0: raise ValueError("Kernel must be a nonempty two-dimensional array.")
    if any(n % 2 == 0 for n in kernel.shape): raise ValueError("Kernel dimensions must be odd.")
    result = kernel.astype(np.float64, copy=True)
    if not np.isfinite(result).all(): raise ValueError("Kernel values must be finite.")
    return result

def _size(size):
    if isinstance(size, (bool, np.bool_)) or not isinstance(size, (int, np.integer)): raise TypeError("Window size must be an odd integer.")
    size = int(size)
    if size < 1 or size > 15 or size % 2 == 0: raise ValueError("Window size must be an odd integer between 1 and 15.")
    return size

def _sigma(sigma):
    if isinstance(sigma, (bool, np.bool_)) or not isinstance(sigma, Real): raise TypeError("Sigma must be a positive real scalar.")
    value = float(sigma)
    if not np.isfinite(value) or value <= 0: raise ValueError("Sigma must be finite and positive.")
    return value

def _samples(image, y, x, ry, rx):
    """Return a float64 neighborhood using the approved zero-padding rule."""
    shape = (2 * ry + 1, 2 * rx + 1) if image.ndim == 2 else (2 * ry + 1, 2 * rx + 1, 3)
    samples = np.zeros(shape, dtype=np.float64)
    for j in range(-ry, ry + 1):
        source_y = y + j
        if source_y < 0 or source_y >= image.shape[0]:
            continue
        for i in range(-rx, rx + 1):
            source_x = x + i
            if source_x < 0 or source_x >= image.shape[1]:
                continue
            samples[j + ry, i + rx] = image[source_y, source_x]
    return samples

def _response(image, kernel):
    k = _kernel(kernel); flipped = k[::-1, ::-1]; ry, rx = k.shape[0]//2, k.shape[1]//2
    result = np.zeros(image.shape, dtype=np.float64)
    for y in range(image.shape[0]):
        for x in range(image.shape[1]):
            n = _samples(image,y,x,ry,rx)
            if image.ndim == 2: result[y,x] = np.sum(n * flipped)
            else:
                for c in range(3): result[y,x,c] = np.sum(n[:,:,c] * flipped)
    return result

def convolve2d(image, kernel, *, divisor=1.0):
    """True convolution with both-axis kernel flipping and zero padding."""
    validate_image_array(image); k = _kernel(kernel)
    if isinstance(divisor,(bool,np.bool_)) or not isinstance(divisor,Real): raise TypeError("Divisor must be a finite nonzero real scalar.")
    d=float(divisor)
    if not np.isfinite(d) or d == 0: raise ValueError("Divisor must be finite and nonzero.")
    return to_uint8(_response(image,k)/d)

def mean_blur(image, size=3):
    n=_size(size); return convolve2d(image,np.ones((n,n),dtype=np.float64),divisor=float(n*n))

def gaussian_kernel(size=3, sigma=1.0):
    n=_size(size); s=_sigma(sigma); r=n//2; k=np.zeros((n,n),dtype=np.float64)
    for y in range(-r,r+1):
        for x in range(-r,r+1): k[y+r,x+r]=np.exp(-(x*x+y*y)/(2*s*s))
    return k/np.sum(k)

def gaussian_blur(image, size=3, sigma=1.0): return convolve2d(image,gaussian_kernel(size,sigma))

def median_filter(image, size=3):
    validate_image_array(image); n=_size(size); r=n//2; result=np.zeros(image.shape,dtype=np.uint8)
    for y in range(image.shape[0]):
        for x in range(image.shape[1]):
            values=_samples(image,y,x,r,r)
            if image.ndim==2:
                ordered=sorted(values.reshape(-1).tolist()); result[y,x]=int(np.floor(ordered[len(ordered)//2]+.5))
            else:
                for c in range(3):
                    ordered=sorted(values[:,:,c].reshape(-1).tolist()); result[y,x,c]=int(np.floor(ordered[len(ordered)//2]+.5))
    return result

def sharpen(image): return convolve2d(image,np.array([[0,-1,0],[-1,5,-1],[0,-1,0]],dtype=np.float64))

def edge_detection(image):
    validate_image_array(image)
    gx=_response(image,np.array([[-1,0,1],[-2,0,2],[-1,0,1]],dtype=np.float64))
    gy=_response(image,np.array([[-1,-2,-1],[0,0,0],[1,2,1]],dtype=np.float64))
    return to_uint8(np.sqrt(gx*gx+gy*gy))

def emboss(image):
    validate_image_array(image)
    return to_uint8(_response(image,np.array([[-2,-1,0],[-1,1,1],[0,1,2]],dtype=np.float64))+128.0)
