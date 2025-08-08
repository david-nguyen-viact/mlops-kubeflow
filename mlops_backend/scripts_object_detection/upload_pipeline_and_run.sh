source scripts/mlops_settings.sh

# Run ID should be made from source code ID, for example: Github SHA
RUN_ID=$(date +%Y%m%d-%H%M%S)

echo "Run ID: $RUN_ID"

PIPELINE_ID=$(python tools/publish.py --username $USERNAME --password $PASSWORD --kfp_host $HOST --pipeline_name $PIPELINE_NAME --namespace $NAMESPACE --pipeline_file_path $PIPELINE_PATH --run_id $RUN_ID | tail -1)

echo "Pipeline ID: $PIPELINE_ID"
echo "Running..."

python tools/run.py --username $USERNAME --password $PASSWORD --kfp_host $HOST \
     --namespace $NAMESPACE --pipeline_id $PIPELINE_ID \
     --run_name $RUN_NAME --experiment_name $EXPERIMENT_NAME --datasets "not_used_now"

echo "Launched training. Check your Kubeflow Dashboard!"
echo "DONE!"