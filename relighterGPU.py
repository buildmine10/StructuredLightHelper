import torch
from PIL import Image
import glob
from tqdm import tqdm
import math
import numpy as np

# Select device
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Load all 23 images as RGB, convert to tensors, move to GPU
image_paths = glob.glob("./StructuredLightImages/*.png")

print(image_paths)
images = [
    torch.from_numpy(np.array(Image.open(p).convert("RGB"))).reshape(Image.open(p).size[1], Image.open(p).size[0], 3).permute(2, 0, 1).float().to(device)
    for p in image_paths
]

# OR simplified, faster version:
# images = [torch.from_numpy(np.array(Image.open(p).convert("RGB"))).permute(2, 0, 1).float().to(device) for p in image_paths]

# Final output image (initialized to zeros)

final_image = torch.zeros_like(images[0])

#print(final_image.shape)

def lightFromOnePixel(pixel_index: int):
    set_a = []
    set_b = []

    greyCode = pixel_index ^ (pixel_index >> 1)

    for i in range(1, len(images)):
        mask = 1 << (i - 1)
        if (greyCode & mask) != 0:
            set_a.append(images[i])
        else:
            set_b.append(images[i])

    min_image = torch.min(torch.stack(set_a), dim=0).values
    max_image = torch.max(torch.stack(set_b), dim=0).values

    # Compute difference and clip
    result = (min_image - max_image).clamp(0, 255)
    #result = (min_image).clamp(0, 255) * pixel_color
    return result



# Run over a pixel index range
targetLight = "./TargetLighting/target3.png"

#Resize the target light image to the image size that the structured light used
light = np.array(Image.open(targetLight).convert("RGB").resize((128,128), Image.LANCZOS))


print(light.shape)

#Relight the image
counter = 0
for i in tqdm(range(light.shape[0])):
    for j in range(light.shape[1]):
        counter += 1
        if light[i][j][0] == 0:
            continue

        final_image += lightFromOnePixel(counter) * torch.from_numpy((light[i][j] / 255.0)).view(3, 1, 1).cuda()

        

# Clip result before saving
final_image += images[-1]#Add the light that doesn't come from the projector
final_image = final_image.clamp(0, 255).byte().permute(1, 2, 0).cpu().numpy()

# Save result
Image.fromarray(final_image, mode="RGB").save("result.png")
