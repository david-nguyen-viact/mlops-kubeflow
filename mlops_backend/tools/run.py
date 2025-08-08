import kfp
import argparse
from utils.auth import get_session_cookie


def main():
    # Demonstrating how to access KFP API (run pipeine)

    parser = argparse.ArgumentParser("run pipeline")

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
        "--pipeline_id",
        type=str,
        required=True,
        help="Pipeline Id"
    )

    parser.add_argument(
        "--run_name",
        type=str,
        required=True,
        help="KFP run name "
    )

    parser.add_argument(
        "--experiment_name",
        type=str,
        required=False,
        default="Default",
        help="Kubeflow experiment name "
    )

    parser.add_argument(
        "--datasets",
        type=str,
        required=True,
        help="Datasets"
    )

    args = parser.parse_args()
    
    cookies = get_session_cookie(args.kfp_host, args.username, args.password)  # noqa: E501
    client = kfp.Client(host=args.kfp_host, cookies=f"authservice_session={cookies}", namespace=args.namespace)  # noqa: E501

    exp = client.get_experiment(experiment_name=args.experiment_name, namespace=args.namespace)  # noqa: E501

    pipeline_params = {}
    datasets = args.datasets.split(',')

    for dataset in datasets:
        pipeline_params["dataset"] = dataset
        client.run_pipeline(exp.id,
                            job_name=args.run_name,
                            params=pipeline_params,
                            pipeline_id=args.pipeline_id)


if __name__ == '__main__':
    exit(main())
