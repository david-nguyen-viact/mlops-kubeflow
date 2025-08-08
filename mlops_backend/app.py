import requests
from datetime import datetime
import base64
import cv2
import os
import numpy as np
import json
from loguru import logger
from flask import request, send_from_directory, redirect
from connections import minio_client, kfp_client, KFP_COOKIES
from utils.helpers import get_or_create_pipeline, get_or_create_experiment
from config import KFP_NAMESPACE
from models import AIModel
from db import db, app
import uuid
import onnxruntime

g_model = None
g_current_model_name = None


@app.route('/static/<path:path>')
def send_static(path):
    return send_from_directory('static', path)


@app.route('/')
def redirect_home():
    return redirect("/static/index.html", code=302)


@app.route("/train", methods=["POST"])
def trigger_train():
    body = request.get_json(force=True)
    pipeline_name = body.get("pipeline_name")
    experiment_name = pipeline_name
    pipeline_version = datetime.now().strftime("%Y%m%d_%H%M%S")

    pipeline_params = body.get("params", {})
    run_name = f"{pipeline_name} ({pipeline_version})"

    # Upload a new version of pipeline
    pipeline_description = "Deep learning pipeline"
    pipeline, pipeline_version = get_or_create_pipeline(
        kfp_client, pipeline_name, pipeline_description, pipeline_version)

    # Run the pipeline
    experiment = get_or_create_experiment(
        kfp_client, experiment_name, namespace=KFP_NAMESPACE)
    run = kfp_client.run_pipeline(experiment.id,
                                  job_name=run_name,
                                  params=pipeline_params,
                                  pipeline_id=pipeline.id,
                                  version_id=pipeline_version.id
                                  )

    return {"success": True, "pipeline_id": pipeline.id, "run_id": run.id}


@app.route('/datasets')
def get_data():
    data = {}
    buckets = minio_client.list_buckets()

    data["buckets"] = []
    for bucket in buckets:
        data["buckets"].append({
            "name": bucket.name,
            "creation_date": bucket.creation_date
        })

    objects = minio_client.list_objects("datasets", prefix="/")
    data["datasets"] = []
    for obj in objects:
        data["datasets"].append({
            "name": obj.object_name
        })

    return data


@app.route("/runs/<run_id>", methods=["GET"])
def get_run(run_id):
    run_detail = kfp_client.get_run(run_id).to_dict()
    run_detail["pipeline_runtime"]["workflow_manifest"] = json.loads(
        run_detail["pipeline_runtime"]["workflow_manifest"])
    nodes = []
    if "nodes" in run_detail["pipeline_runtime"]["workflow_manifest"]["status"]:
        nodes = run_detail["pipeline_runtime"]["workflow_manifest"]["status"]["nodes"]
    return {
        "run_detail": run_detail,
        "nodes": nodes,
    }


@app.route("/runs/<run_id>/<task_id>/logs", methods=["GET"])
def get_task_log(run_id, task_id):
    url = f"http://107.120.70.138:8085/pipeline/k8s/pod/logs?podname={task_id}&runid={run_id}&podnamespace={KFP_NAMESPACE}"

    try:
        response = requests.get(
            url=url,
            cookies={"authservice_session": KFP_COOKIES}
        ).content
        return response
    except Exception as e:
        logger.error(f"Could not get task instances {e}")

    return {"error": "Could not get task log"}


@app.route("/health", methods=["GET"])
def index():
    return "Alive!"


@app.route("/register_model", methods=["POST"])
def register_model():
    if 'file' not in request.files:
        return ""
    file = request.files['file']
    model_name = str(uuid.uuid4()) + ".onnx"
    model_path = os.path.join("trained_models", str(model_name))
    file.save(model_path)
    model = AIModel(model_name, model_path)
    db.session.add(model)
    db.session.commit()
    return ""


def get_latest_model():
    models = AIModel.query.order_by(AIModel.created_date.desc()).all()
    if len(models) == 0:
        return None
    return models[0]


@app.route('/run_inference', methods=["POST"])
def run_inference():
    """Run inference using trained model
    """
    global g_model, g_current_model_name
    content = request.get_json(force=True)

    img = base64.b64decode(content["image"])
    jpg_as_np = np.frombuffer(img, dtype=np.uint8)
    img = cv2.imdecode(jpg_as_np, flags=1)

    ai_models = db.session.query(AIModel).order_by(
        AIModel.created_date.desc()).all()
    if ai_models:
        for model in ai_models:
            print("{} - {}".format(model.name, model.path))

    latest_model = get_latest_model()
    if latest_model is None:
        return "No model found"

    if g_model is None or (g_current_model_name != latest_model.name):
        g_model = onnxruntime.InferenceSession(latest_model.path, None)
        g_current_model_name = latest_model.name

    input_name = g_model.get_inputs()[0].name
    output_name = g_model.get_outputs()[0].name

    img = cv2.resize(img, dsize=(224, 224), interpolation=cv2.INTER_AREA)
    img = img.reshape((1, 224, 224, 3)).astype(np.float32)
    img = img / 255.0

    outputs = g_model.run([output_name], {input_name: img})

    return {"success": True, "outputs": outputs[0].tolist()}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
