import kfp
import os
import argparse
from utils.auth import get_session_cookie


def main():
    # Demonstrating how to access KFP API (publish pipeine)

    parser = argparse.ArgumentParser("publish pipeline")

    parser.add_argument(
        "--run_id",
        type=str,
        required=False,
        default="default",
        help="unique CI run id"
    )

    parser.add_argument(
        "--kfp_host",
        type=str,
        required=False,
        default="http://localhost:8085/pipeline",
        help="KFP endpoint"
    )

    parser.add_argument(
        "--username",
        type=str,
        required=True,
        help="Username"
    )

    parser.add_argument(
        "--password",
        type=str,
        required=True,
        help="Password"
    )

    parser.add_argument(
        "--namespace",
        type=str,
        required=True,
        help="Kubeflow namespace"
    )

    parser.add_argument(
        "--pipeline_file_path",
        type=str,
        required=False,
        default="train/cnn.py.tar.gz",
        help="KFP pipeline file path"
    )

    parser.add_argument(
        "--pipeline_name",
        type=str,
        required=True,
        help="KFP pipeline name "
    )
    

    args = parser.parse_args()

    pipeline_file_path = args.pipeline_file_path
    pipeline_name = "{0}-{1}".format(args.pipeline_name, args.run_id)

    cookies = get_session_cookie(args.kfp_host, args.username, args.password)  # noqa: E501
    client = kfp.Client(host=args.kfp_host, cookies=f"authservice_session={cookies}", namespace=args.namespace)  # noqa: E501

    pipeline_file = os.path.join(pipeline_file_path)
    pipeline = client.pipeline_uploads.upload_pipeline(pipeline_file, name=pipeline_name)  # noqa: E501
    print(pipeline)
    return pipeline.id


if __name__ == '__main__':
    print(main())
