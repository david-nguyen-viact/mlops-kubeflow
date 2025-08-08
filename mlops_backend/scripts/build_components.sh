source scripts/mlops_settings.sh

cwd=$(pwd)

cd components/image_classification/data_preparation
DOCKER_REGISTRY=$DOCKER_REGISTRY bash build_image.sh
cd $cwd

cd components/image_classification/training
DOCKER_REGISTRY=$DOCKER_REGISTRY bash build_image.sh
cd $cwd

cd components/image_classification/evaluation
DOCKER_REGISTRY=$DOCKER_REGISTRY bash build_image.sh
cd $cwd

cd components/image_classification/model_validation
DOCKER_REGISTRY=$DOCKER_REGISTRY bash build_image.sh
cd $cwd

cd components/image_classification/model_conversion
DOCKER_REGISTRY=$DOCKER_REGISTRY bash build_image.sh
cd $cwd

cd components/image_classification/model_deployment
DOCKER_REGISTRY=$DOCKER_REGISTRY bash build_image.sh
cd $cwd

# Packaging the pipelines
cd $cwd
python pipelines/image_classification.py