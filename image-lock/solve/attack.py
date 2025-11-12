#!/usr/bin/env nix-shell
#! nix-shell --pure -I nixpkgs=https://github.com/NixOS/nixpkgs/archive/c23193b943c6c689d70ee98ce3128239ed9e32d1.tar.gz -i python3 -p python3 -p python3Packages.requests -p python3Packages.numpy -p python3Packages.pillow

import io
import sys
import requests
import numpy as np
from PIL import Image

TARGET = sys.argv[1]
session = requests.Session()


def test_image(img):
    img = Image.fromarray(img.astype(np.uint8))
    buf = io.BytesIO()
    img.save(buf, "bmp")
    imgdata = buf.getvalue()

    response = session.post(TARGET, files={"image": ("image.bmp", imgdata, "image/bmp")})
    response.raise_for_status()
    result = response.json()
    flag = result.get('flag', None)
    if flag is not None:
        print("Got flag: " + flag)
        sys.exit()
    return result['similarity']

# You could start with any image, this script uses one at 98% similarity so it finishes fast
image = Image.open('solve/checkpoint.bmp')
image = np.array(image).astype(np.uint8)
similarity = test_image(image)
i = 1

while True:
    noise = np.array(np.random.normal(scale=50 * (1.0-similarity), size=image.shape)).astype(np.int8)
    guess = np.clip(image + noise, 0, 255)
    guess_similarity = test_image(guess)
    i += 1
    if guess_similarity > similarity:
        image = guess
        similarity = guess_similarity
        print("Improved to %0.4f after %d attempts" % (similarity, i))
