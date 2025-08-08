import zipfile
import logging
import argparse
import pathlib
import json
import os
import shutil
import gdown
import urllib.request
import json
import argparse
import funcy
from sklearn.model_selection import train_test_split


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


def output_artifact(input_folder, output_artifact):
    """
    Output prepared dataset
    Output (output_artifact) are typically written to a single file. In some cases, you may need to return a directory of files as an output. In this case, create a directory at the output path and write the output files to that location. In both cases, it may be necessary to create parent directories if they do not exist. Source: https://www.kubeflow.org/docs/components/pipelines/sdk/component-development/
    """
    print(f"Output artifact to {output_artifact}")
    path = pathlib.Path(output_artifact)
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(input_folder, output_artifact)


def save_coco(file, info, licenses, images, annotations, categories):
    with open(file, 'wt', encoding='UTF-8') as coco:
        json.dump({'info': info, 'licenses': licenses, 'images': images,
                   'annotations': annotations, 'categories': categories}, coco, indent=2, sort_keys=True)


def filter_annotations(annotations, images):
    image_ids = funcy.lmap(lambda i: int(i['id']), images)
    return funcy.lfilter(lambda a: int(a['image_id']) in image_ids, annotations)


def main():
    parser = argparse.ArgumentParser(description='Data Preparation')
    parser.add_argument('--raw_dataset_path', type=str, required=True,
                        help='Path to dataset on storage.')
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
    annotations_path = os.path.join(dataset_path, "annotations")
    # split_resize_data("./data", "./data_split", train_ratio,
    #                   val_ratio, max_image_size)
    with open(args.annotations, 'rt', encoding='UTF-8') as annotations:
        coco = json.load(annotations)
        info = coco['info']
        licenses = coco['licenses']
        images = coco['images']
        annotations = coco['annotations']
        categories = coco['categories']

        number_of_images = len(images)

        images_with_annotations = funcy.lmap(lambda a: int(a['image_id']), annotations)

        if args.having_annotations:
            images = funcy.lremove(lambda i: i['id'] not in images_with_annotations, images)

        x, y = train_test_split(images, train_size=args.split)

        save_coco(args.train, info, licenses, x, filter_annotations(annotations, x), categories)
        save_coco(args.test, info, licenses, y, filter_annotations(annotations, y), categories)

        print("Saved {} entries in {} and {} in {}".format(len(x), args.train, len(y), args.test))

    print("\n# Step: Prepare output artifact")
    run_id = output_artifact("./data_split", output)


if __name__ == "__main__":
    main()
