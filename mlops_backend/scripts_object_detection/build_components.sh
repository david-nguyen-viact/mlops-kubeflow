source scripts/mlops_settings.sh

cwd=$(pwd)

cd components/object_detection/data_preparation
DOCKER_REGISTRY=$DOCKER_REGISTRY bash build_image.sh
cd $cwd

cd components/object_detection/training
DOCKER_REGISTRY=$DOCKER_REGISTRY bash build_image.sh
cd $cwd

cd components/object_detection/evaluation
DOCKER_REGISTRY=$DOCKER_REGISTRY bash build_image.sh
cd $cwd

cd components/object_detection/model_validation
DOCKER_REGISTRY=$DOCKER_REGISTRY bash build_image.sh
cd $cwd

cd components/object_detection/model_conversion
DOCKER_REGISTRY=$DOCKER_REGISTRY bash build_image.sh
cd $cwd

cd components/object_detection/model_deployment
DOCKER_REGISTRY=$DOCKER_REGISTRY bash build_image.sh
cd $cwd

# Packaging the pipelines
cd $cwd
python pipelines/object_detection.py