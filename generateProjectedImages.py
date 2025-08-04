from PIL import Image
import math

# Start of configuration variables
# Define image dimensions
width, height = 128, 128
# End of configuration variables

def generateImage(width, height, bitNumber, filename):
    # Create a new RGB image
    image = Image.new('RGB', (width, height))

    

    mask = 1 << bitNumber


    # Loop over each pixel and set its color
    for x in range(width):
        for y in range(height):
            index = x + y * width + 1

            greyCode = index ^ (index >> 1)
            #print(greyCode)
            color = 0

            if greyCode & mask != 0:
                color = 255

            image.putpixel((x, y), (color, color, color))

    # Save and show the image
    image.save(filename)

def generateWhiteImage(width, height, filename):
    # Create a new RGB image
    image = Image.new('RGB', (width, height))

    # Loop over each pixel and set its color
    for x in range(width):
        for y in range(height):                
            color = 255
            image.putpixel((x, y), (color, color, color))

    # Save and show the image
    image.save(filename)


#This is the number of bits needed to index all the pixels in the structure light images
#It is also the number of structure light images that are needed
requiredBits = math.floor(math.log2(width * height) + 1)

#Generate an additional fully light image
generateWhiteImage(width, height, f"Projections/Projection{0}.png")


for i in range(requiredBits + 1):
   generateImage(width, height, i, f"Projections/Projection{i + 1}.png")