import numpy as np
import random
import shutil
import glob
import time
import cv2
import os
import sys
import json
import argparse
import logging
import pathlib
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator


def main(argv):

    parser = argparse.ArgumentParser(
        description='Evaluate image classification model')
    parser.add_argument('--dataset', type=str, required=True,
                        help='Path to dataset. Containing train, val, test folder')
    parser.add_argument('--model', type=str, required=True,
                        help='Path to pretrained model')
    parser.add_argument('--metrics', type=str, required=False, default="accuracy",
                        help='Evaluation metrics. Separated by `:`. Eg: accuracy:f1')
    parser.add_argument('--eval_result', type=str,
                        required=True, help='Path to evaluation result')
    args = parser.parse_args()

    input_data_folder = args.dataset
    test_dir = os.path.join(input_data_folder, "val")
    test_aug = ImageDataGenerator(rescale=1/255.)

    test_gen = test_aug.flow_from_directory(test_dir,
                                            class_mode="categorical",
                                            target_size=(224, 224),
                                            color_mode="rgb",
                                            batch_size=1
                                            )
    num_classes = len(test_gen.class_indices.keys())
    print("Set number of classes to {}".format(num_classes))

    print("Loading model weight...")
    model = tf.keras.models.load_model(args.model)
    metrics = args.metrics.split(":")
    model.compile(metrics=metrics)

    print("Evaluating model...")
    raw_eval_result = model.evaluate(test_gen)

    result = {"metrics": []}
    for metric in metrics:
        if metric != "accuracy":
            return  # TODO: support more metrics
        result["metrics"].append({
            # The name of the metric. Visualized as the column name in the runs table.
            'name': metric,
            # The value of the metric. Must be a numeric value.
            'numberValue':  raw_eval_result[1],
            # The optional format of the metric. Supported values are "RAW" (displayed in raw format) and "PERCENTAGE" (displayed in percentage format).
            'format': "PERCENTAGE",
        })

    # Write result to file
    path = pathlib.Path(args.eval_result)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(result, f)


if __name__ == "__main__":
    main(sys.argv[1:])
