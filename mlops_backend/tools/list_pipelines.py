import kfp
import argparse
from utils.auth import get_session_cookie


def main():
    # Demonstrating how to access KFP API (list of pipeines)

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

    args = parser.parse_args()
    cookies = get_session_cookie(args.kfp_host, args.username, args.password)  # noqa: E501
    client = kfp.Client(host=args.kfp_host, cookies=f"authservice_session={cookies}")
    pipelines = client.list_pipelines()
    print(pipelines)


if __name__ == '__main__':
    exit(main())
