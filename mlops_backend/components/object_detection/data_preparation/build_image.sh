export DOCKER_REGISTRY="107.120.70.138:5000/"
sudo docker build -t object_detection_data_prepare -t "$DOCKER_REGISTRY"object_detection_data_prepare .
sudo docker push "$DOCKER_REGISTRY"object_detection_data_prepare