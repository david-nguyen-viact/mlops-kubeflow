export DOCKER_REGISTRY="107.120.70.138:5000/"
sudo docker build -t image_classifier_eval -t "$DOCKER_REGISTRY"image_classifier_eval .
sudo docker push "$DOCKER_REGISTRY"image_classifier_eval