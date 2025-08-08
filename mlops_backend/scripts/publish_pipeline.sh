source scripts/mlops_settings.sh

python tools/publish.py --username $USERNAME --password $PASSWORD --kfp_host $HOST --pipeline_name "cnn_pipeline" --namespace "kubeflow-user-example-com" --run_id "default"