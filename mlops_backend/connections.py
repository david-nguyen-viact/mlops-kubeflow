import os

import kfp

from minio import Minio
from utils.auth import get_session_cookie
from config import *

# Set environment for Minio and MLFlow
os.environ["S3_ENDPOINT"] = "minio:9000"
os.environ["AWS_ACCESS_KEY_ID"] = "minioadmin"
os.environ["AWS_SECRET_ACCESS_KEY"] = "minioadmin"
os.environ["MLFLOW_S3_ENDPOINT_URL"] = f"http://minio:9000"
minio_client = Minio(
    os.environ["S3_ENDPOINT"],
    access_key=os.environ["AWS_ACCESS_KEY_ID"],
    secret_key=os.environ["AWS_SECRET_ACCESS_KEY"],
    secure=False
)

KFP_COOKIES = get_session_cookie(KFP_HOST, KFP_USERNAME, KFP_PASSWORD)
kfp_client = kfp.Client(
    host=KFP_HOST, cookies=f"authservice_session={KFP_COOKIES}")
