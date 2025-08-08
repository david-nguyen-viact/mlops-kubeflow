import zipfile
import os
import logging
import argparse
import random
import pathlib
import json
import math
import shutil
import cv2
import gdown
import urllib.request


def download_data(url, extract_path):
    """
    Download and extract data 
    """
    download_obj = "dataset.zip"
    if "drive.google" in url:
        print(f"Downloading data from Google Drive: {url}")
        gdown.download(url=url, output=download_obj,
                       quiet=False, fuzzy=True)
    else:
        print(f"Downloading data from HTTP URL: {url}")
        urllib.request.urlretrieve(url, download_obj)
    with zipfile.ZipFile(download_obj, 'r') as zip_ref:
        zip_ref.extractall(extract_path)


def copy_resize_images(image_infos, target_path, max_image_size=-1):
    """
    Copy and resize images
    """
    for img_info in image_infos:
        cls = img_info["class"]
        image_path = img_info["image_path"]
        full_path = img_info["full_path"]
        img = cv2.imread(full_path)
        h, w = img.shape[:2]
        if max_image_size != -1 and (h > max_image_size or w > max_image_size):
            r = float(max_image_size) / max(w, h)
            img = cv2.resize(img, None, fx=r, fy=r)
        class_path = os.path.join(target_path, cls)
        if not os.path.isdir(class_path):
            pathlib.Path(class_path).mkdir(parents=True, exist_ok=True)
        cv2.imwrite(os.path.join(class_path, image_path), img)


def split_resize_data(raw_data_path, split_path, train_ratio, val_ratio, max_image_size, random_seed=42, img_exts=[".png", ".jpg", ".jpeg", ".bmp"]):
    """Split data to train/val/test (test is optional)

    Args:
        raw_data_path: Path to raw data folder
        split_path: Output path
    """
    classes = os.listdir(raw_data_path)
    images = []
    for cls in classes:
        class_path = os.path.join(raw_data_path, cls)
        image_paths = [f for f in os.listdir(class_path) if os.path.splitext(f)[
            1].lower() in img_exts]
        for image_path in image_paths:
            images.append({
                "class": cls,
                "image_path": image_path,
                "full_path": os.path.join(class_path, image_path)
            })

    random.seed(random_seed)
    random.shuffle(images)

    print(f"Total number of images: { len(images) }")
    train_end = math.ceil(int(len(images) * train_ratio))
    print(f"Train: { train_end } images")
    val_end = min(len(images), int(
        train_end + math.ceil(len(images) * val_ratio)))
    print(f"Validation: { val_end - train_end } images")
    copy_resize_images(images[:train_end], os.path.join(
        split_path, "train"), max_image_size=max_image_size)
    copy_resize_images(images[train_end:val_end], os.path.join(
        split_path, "val"), max_image_size=max_image_size)
    if val_end != len(images):
        print(f"Test: { len(images) - val_end } images")
        copy_resize_images(images[val_end:], os.path.join(
            split_path, "test"), max_image_size=max_image_size)


def zipdir(path, ziph):
    length = len(path)
    for root, dirs, files in os.walk(path):
        folder = root[length:]  # path without "parent"
        for file in files:
            ziph.write(os.path.join(root, file), os.path.join(folder, file))


def output_artifact(input_folder, output_artifact):
    """
    Output prepared dataset
    Output (output_artifact) are typically written to a single file. In some cases, you may need to return a directory of files as an output. In this case, create a directory at the output path and write the output files to that location. In both cases, it may be necessary to create parent directories if they do not exist. Source: https://www.kubeflow.org/docs/components/pipelines/sdk/component-development/
    """
    print(f"Output artifact to {output_artifact}")
    path = pathlib.Path(output_artifact)
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(input_folder, output_artifact)


def main():
    parser = argparse.ArgumentParser(description='Data Preparation')
    parser.add_argument('--raw_dataset_path', type=str, required=True,
                        help='Path to dataset on storage (.zip file).')
    parser.add_argument('--train_val_ratio', type=str, required=True,
                        help='Train/validation ratio. Eg: "0.8:0.2".')
    parser.add_argument('--max_image_size', type=int,
                        required=True, help='Max image size.')
    parser.add_argument('--output', type=str, required=True,
                        help='Output path to prepared data.')
    args = parser.parse_args()

    dataset_path = args.raw_dataset_path
    train_val_ratio = args.train_val_ratio
    output = args.output
    try:
        train_ratio = float(train_val_ratio.split(":")[0])
        val_ratio = float(train_val_ratio.split(":")[1])
        assert(0 < train_ratio and train_ratio < 1)
        assert(0 < val_ratio and val_ratio < 1)
    except:
        logging.error(
            "train_val_ratio should be <float>:<float>. For example: 0.8:0.2.")
        exit(1)
    max_image_size = args.max_image_size

    print("\n# Step: Download data")
    download_data(dataset_path, extract_path="./data")

    print("\n# Step: Split data")
    split_resize_data("./data", "./data_split", train_ratio,
                      val_ratio, max_image_size)

    print("\n# Step: Prepare output artifact")
    run_id = output_artifact("./data_split", output)


if __name__ == "__main__":
    main()
