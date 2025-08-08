import json
import sys
import pathlib
import argparse


def main(argv):

    parser = argparse.ArgumentParser(
        description='Validate image classification model based on evaluation result')
    parser.add_argument('--eval_result', type=str,
                        required=True, help='Path to evaluation result')
    parser.add_argument('--is_valid_model', type=str,
                        required=True, help='Path to result file of validation')
    parser.add_argument('--metric_name', type=str, required=False,
                        default='accuracy', help='Metric name for validation')
    parser.add_argument('--metric_threshold', type=float,
                        required=False, default=0.8, help='Metric value threshold')
    args = parser.parse_args()

    # Read metric
    with open(args.eval_result, "r") as f:
        data = json.load(f)
    metric_value = 0.0
    for metric in data["metrics"]:
        if metric["name"] == args.metric_name:
            metric_value = metric["numberValue"]
            break

    # Validate model
    is_valid_model = metric_value >= args.metric_threshold

    # Write result to file
    path = pathlib.Path(args.is_valid_model)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        f.write(str(is_valid_model))


if __name__ == "__main__":
    main(sys.argv[1:])
