import numpy as np
import random
import shutil
import glob
import time
import cv2
import os
import sys
import zipfile
import argparse
import logging
import pathlib
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import *
from tensorflow.keras.models import *


def main(argv):

    parser = argparse.ArgumentParser(
        description='Train image classification model')
    parser.add_argument('--dataset', type=str,
                        required=True, help='Input dataset')
    parser.add_argument('--image_size', type=int,
                        required=True, help='Input image size for model')
    parser.add_argument('--num_epochs', type=int,
                        required=True, help='Number of epochs')
    parser.add_argument('--learning_rate', type=float,
                        default=0.0001, required=False, help='Learning rate')
    parser.add_argument('--batch_size', type=int,
                        required=True, help='Batch size')
    parser.add_argument('--output_model', type=str,
                        required=True, help='Path to output model')
    parser.add_argument('--freeze_backbone', type=bool, required=False,
                        default=True, help='Option to freeze backbone when training')
    args = parser.parse_args()

    input_data_folder = args.dataset
    image_size = args.image_size
    train_dir = os.path.join(input_data_folder, "train")
    val_dir = os.path.join(input_data_folder, "val")

    train_aug = ImageDataGenerator(rescale=1/255.)
    val_aug = ImageDataGenerator(rescale=1/255.)

    print("Training data")
    train_gen = train_aug.flow_from_directory(train_dir,
                                              class_mode="categorical",
                                              target_size=(
                                                  image_size, image_size),
                                              color_mode="rgb",
                                              shuffle=True,
                                              batch_size=args.batch_size
                                              )
    print("Validation data")
    val_gen = train_aug.flow_from_directory(val_dir,
                                            class_mode="categorical",
                                            target_size=(
                                                image_size, image_size),
                                            color_mode="rgb",
                                            shuffle=False,
                                            batch_size=args.batch_size
                                            )
    num_classes = len(train_gen.class_indices.keys())
    print("Set number of classes to {}".format(num_classes))

    print("Building model...")
    base_model = tf.keras.applications.MobileNetV2(input_shape=(image_size, image_size, 3),
                                                   include_top=False,
                                                   weights='imagenet')
    base_model.trainable = not args.freeze_backbone
    model = tf.keras.Sequential()
    model.add(base_model)
    model.add(tf.keras.layers.GlobalAveragePooling2D())
    model.add(tf.keras.layers.Dense(256, activation='relu'))
    model.add(tf.keras.layers.Dropout(0.2))
    model.add(tf.keras.layers.Dense(num_classes, activation='softmax'))
    model.compile(loss=tf.keras.losses.CategoricalCrossentropy(),
                  optimizer=tf.keras.optimizers.Adam(args.learning_rate),
                  metrics=["accuracy"])

    print("Training model...")
    history = model.fit(train_gen,
                        steps_per_epoch=len(
                            train_gen.filenames) // args.batch_size,
                        validation_data=val_gen,
                        validation_steps=len(
                            val_gen.filenames) // args.batch_size,
                        epochs=args.num_epochs
                        )

    path = pathlib.Path(args.output_model)
    path.parent.mkdir(parents=True, exist_ok=True)
    model.save(args.output_model)
    print(f"Saved model to {path}")


if __name__ == "__main__":
    main(sys.argv[1:])
