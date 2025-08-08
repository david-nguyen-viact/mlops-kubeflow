import argparse
from utils.auth import get_session_cookie


def main():
    # Obtain an authentication token from Kubeflow

    parser = argparse.ArgumentParser("Kubeflow token")

    parser.add_argument(
        "--kfp_host",
        type=str,
        required=True,
        help="Kubeflow endpoint"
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

    token = get_session_cookie(args.kfp_host, args.username, args.password)  # noqa: E501
    return token


if __name__ == '__main__':
    print(main())
