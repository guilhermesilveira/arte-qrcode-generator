from tqdm import tqdm
import qrcode
import random
import cv2
from PIL import Image, ImageEnhance
import numpy as np
import os


def adjust_brightness(image, factor, block, block_size):
    # gets the new space
    delta = (*block_number_to_position(block[0], block[1], block_size),
             *block_number_to_position(block[0] + 1, block[1] + 1, block_size))
    # print(f"Delta: {delta}")

    # gets that croped from the image
    cropped = image.crop(delta)
    enhancer = ImageEnhance.Brightness(cropped)
    enhanced_image = enhancer.enhance(factor)

    # pasted the enhanced_crop into the original image original position
    image.paste(enhanced_image, delta)


def block_number_to_position(x, y, sz):
    return [int(x * sz), int(y * sz)]


def get_blocks(dots_count):
    blocks = []
    for x in range(0, dots_count):
        for y in range(0, dots_count):
            blocks.append((x, y))
    return blocks


# Parameters
uri = "http://guilhermesilveira.org"  # Replace with your target URI
target_image_path = "input.jpg"  # Place your square input image here

FACTOR_RANGE = 0.5
BOX_SIZE = 10
VERSION = 5
# Generate a simple QR code
qr = qrcode.QRCode(version=VERSION, box_size=BOX_SIZE, border=0)
qr.add_data(uri)
# qr.make(fit=True)
qr.make()
qr_img = qr.make_image(fill_color="black", back_color="white")
qr_img = qr_img.convert('RGB')
# saves the image to disk
qr_img.save("qr.jpg")
qr_size = int(qr_img.size[0] / BOX_SIZE)


# Read the target image
target_img = Image.open(target_image_path)

# if not square stops
if target_img.size[0] != target_img.size[1]:
    print("Target image is not square.")
    exit()


# Determine block size based on target image size
block_size = target_img.size[0] // qr_size if target_img.size[0] < target_img.size[1] else target_img.size[1] // qr_size
qr_img_block_size = qr_img.size[0] // qr_size
print(f"Block size: {block_size}")
print(f"QR code size: {qr_size}x{qr_size}")
print(f"QR code image size: {qr_img.size[0]}x{qr_img.size[1]}")
print(f"QR code image block size: {qr_img_block_size}")
print(f"Target image size: {target_img.size[0]}x{target_img.size[1]}")

# Create a directory for intermediate steps
folder_name = os.path.splitext(
    os.path.basename(target_image_path))[0] + "_steps"
os.makedirs(folder_name, exist_ok=True)

detector = cv2.QRCodeDetector()

def process_blocks(iteration, qr_size, qr_img_block_size, block_size, target_img, detector, folder_name, qr_img, uri):
    # Get blocks
    blocks = get_blocks(qr_size)
    print(f"Total blocks: {len(blocks)}")
    step_count = 0

    # starts tqdm
    pbar = tqdm(total=len(blocks), desc="Processing blocks")
    # Process blocks
    while blocks:
        block = random.choice(blocks)
        pbar.update(1)
        pbar.desc = f"{iteration}.Processing block {block}"

        blocks.remove(block)
        # takes the mid point of that block in qt_img
        mid_point = block_number_to_position(
            block[0] + 0.5,
            block[1] + 0.5,
            qr_img_block_size)
        pbar.desc = f"{iteration}. Processing block {block} at {mid_point}"
        # takes the color of the mid point
        avg_color = qr_img.getpixel(mid_point)
        is_brighter = (sum(avg_color) / 3) > 127  # Determine if the block is white

        factor = (1 + FACTOR_RANGE) if is_brighter else (1 - FACTOR_RANGE)
        adjust_brightness(target_img, factor, block, block_size)

        # save every 300 steps
        if step_count % 300 == 0:
            filename = f"{iteration}_step_{step_count}_factor_range_{FACTOR_RANGE}_version_{VERSION}.jpg"
            target_img.save(os.path.join(folder_name, filename))
        step_count += 1

        # Try to read the QR code
        cv_img = np.array(target_img)
        cv_img = cv_img[:, :, ::-1].copy()  # Convert RGB to BGR
        val, _, _ = detector.detectAndDecode(cv_img)
        if val == uri:
            print("QR Code successfully decoded.")
            target_img.save("modified_qr.jpg")
            break
    pbar.close()


# does 10 times, with pbar
for i in tqdm(range(10), desc="Iterations"):
    process_blocks(i, qr_size, qr_img_block_size, block_size, target_img, detector, folder_name, qr_img, uri)
