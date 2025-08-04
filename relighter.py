import numpy as np
from PIL import Image
import glob
from tqdm import tqdm
import math

# Start of configuration variables
structuredLightResolution = (128, 128)

targetLight = "./TargetLighting/target3.png"

saveName = "result.png"
# End of configuration variables

# Load the images
image_paths = glob.glob("./StructuredLightImages/*.png") # or .jpg etc.
images = [np.array(Image.open(p).convert("RGB")) for p in image_paths]


def lightFromOnePixel(pixelIndex):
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
    result_image = np.clip(result_image, 0, 255).astype(np.uint8)

    return result_image


final_image = images[0] * 0


#Resize the target light image to the image size that the structured light used
light = np.array(Image.open(targetLight).convert("RGB").resize(structuredLightResolution, Image.LANCZOS))

#Relight the image
counter = 0
for i in tqdm(range(light.shape[0])):
    for j in range(light.shape[1]):
        counter += 1
        if light[i][j][0] == 0:
            continue

        final_image += (lightFromOnePixel(counter) * (light[i][j] / 255.0)).astype(np.uint8)


final_image += images[-1]#Add the light that doesn't come from the projector

# Save result
Image.fromarray(final_image).save(saveName)
