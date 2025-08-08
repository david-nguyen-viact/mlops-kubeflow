export DOCKER_REGISTRY="107.120.70.138:5000/"
sudo docker build -t image_classifier_validation -t "$DOCKER_REGISTRY"image_classifier_validation .
sudo docker push "$DOCKER_REGISTRY"image_classifier_validation