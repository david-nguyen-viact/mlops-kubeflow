source scripts/mlops_settings.sh

python tools/run.py --username $USERNAME --password $PASSWORD --kfp_host $HOST \
     --namespace "kubeflow-user-example-com" --pipeline_id "0164f69c-b40d-4e29-b4fc-724b155586b9" \
     --run_name "cnn_job" --experiment_name "mlops-anhnv" --datasets "not_used_now"