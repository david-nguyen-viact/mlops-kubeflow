import logging

def get_or_create_pipeline(client,
                    pipeline_name: str,
                    pipeline_description: str, 
                    version: str
                   ):
    pipeline_package_path = f"pipelines/{pipeline_name}.py.tar.gz"
    pipeline_id = client.get_pipeline_id(pipeline_name)
    pipeline_version_name = f"{pipeline_name}_{version}"

    # If no pipeline found by name, create a new pipeline
    # Else get the latest pipeline version
    if pipeline_id is None:
        logging.info(f"Creating a new pipeline: {pipeline_name}")
        pipeline = client.upload_pipeline(
            pipeline_package_path=pipeline_package_path,
            pipeline_name=pipeline_name,
            description=pipeline_description
        )
        return pipeline, pipeline.default_version
    else:
        # Upload a new version
        logging.info(f"Uploading a new pipeline version for: {pipeline_name}")
        pipeline = client.get_pipeline(pipeline_id)
        pipeline_version = client.upload_pipeline_version(
            pipeline_package_path=pipeline_package_path,
            pipeline_id=pipeline_id,
            pipeline_version_name=pipeline_version_name
        )
        return pipeline, pipeline_version


def get_or_create_experiment(client, 
                      name: str,
                      namespace: str
                     ):
    try:
        experiment = client.get_experiment(
            experiment_name=name,
            namespace=namespace
        )
    except Exception:
        logging.info(f"Creating new experiment: {name}")
        experiment = client.create_experiment(name, namespace=namespace)

    return experiment