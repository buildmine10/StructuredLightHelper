import numpy as np
from PIL import Image
import glob
from tqdm import tqdm
import math

# Load all 22 images into a list
image_paths = glob.glob("./StructuredLightImages/*.png") # or .jpg etc.
images = [np.array(Image.open(p).convert("RGB")) for p in image_paths]

# Sanity check
print(image_paths)
assert len(images) == 19

# Split into two sets: first 11 and last 11 (complementary)

def lightFromOnePixel(pixelIndex, pixelColor):
    set_a = []
    set_b = []

    greyCode = pixelIndex ^ (pixelIndex >> 1)

    for i in range(len(images)):
        if i == 0: 
            continue

        j = i - 1
        mask = 1 << j

        if greyCode & mask != 0:
            set_a.append(images[i])
        else:
            set_b.append(images[i])

    # Compute pixel-wise min and max
    min_image = np.minimum.reduce(set_a)
    max_image = np.maximum.reduce(set_b)

    # Subtract min from max
    result_image = min_image.astype(np.int16) - max_image.astype(np.int16)

    # Clip result to valid range (0–255) and convert to uint8
    result_image = np.clip(result_image, 0, 255).astype(np.uint8) * pixelColor

    return result_image


finalImage = images[0] * 0

#finalImage += lightFromOnePixel(math.floor(256*256 / 2), 1)

for i in tqdm(range(257+ 10 *256, 257+ 11 *256)):
    finalImage += lightFromOnePixel(i, 1)

# Save result
Image.fromarray(finalImage).save("result.png")
