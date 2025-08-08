import requests
import argparse


def main():

    parser = argparse.ArgumentParser(description='Deploy model to an endpoint')
    parser.add_argument('--trained_model', type=str,
                        required=True, help='Pretrained model')
    parser.add_argument('--deploy_endpoint', type=str,
                        required=True, help='Deployment endpoin')
    args = parser.parse_args()

    files = {'file': open(args.trained_model, 'rb')}
    requests.post(args.deploy_endpoint, files=files)


if __name__ == "__main__":
    main()
