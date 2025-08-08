import sys
import argparse
import pathlib
import tf2onnx
import tensorflow as tf


def main(argv):

    parser = argparse.ArgumentParser(
        description='Convert image classification model')
    parser.add_argument('--input_model', type=str,
                        required=True, help='Path to pretrained model')
    parser.add_argument('--output_model', type=str,
                        required=True, help='Path to output model')
    parser.add_argument('--input_format', type=str,
                        required=False, default='tf', help='Input model format')
    parser.add_argument('--output_format', type=str, required=False,
                        default='onnx', help='Output model format')
    args = parser.parse_args()

    if args.input_format != "tf" or args.output_format != "onnx":
        print("Error: Only support conversion from TF model to ONNX model now.")
        exit(1)

    print("Loading model weight...")
    model = tf.keras.models.load_model(args.input_model)

    print("Converting model...")
    output_path = pathlib.Path(args.output_model)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    spec = (tf.TensorSpec((1, 224, 224, 3), tf.float32, name="input"),)
    model_proto, _ = tf2onnx.convert.from_keras(
        model, input_signature=spec, opset=12, output_path=output_path)
    output_names = [n.name for n in model_proto.graph.output]
    print("Outputs: ", output_names)


if __name__ == "__main__":
    main(sys.argv[1:])
