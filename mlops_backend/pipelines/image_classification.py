"""Image classification pipeline"""
import kfp
import kfp.dsl as dsl
import kfp.compiler as compiler
from kfp.components import func_to_container_op
import json
import os


# Load operators
image_prepare_op = kfp.components.load_component_from_file(
    "components/image_classification/data_preparation/component.yaml")
train_op = kfp.components.load_component_from_file(
    "components/image_classification/training/component.yaml")
eval_op = kfp.components.load_component_from_file(
    "components/image_classification/evaluation/component.yaml")
model_valid_op = kfp.components.load_component_from_file(
    "components/image_classification/model_validation/component.yaml")
model_convert_op = kfp.components.load_component_from_file(
    "components/image_classification/model_conversion/component.yaml")
model_deploy_op = kfp.components.load_component_from_file(
    "components/image_classification/model_deployment/component.yaml")


@func_to_container_op
def print_op(message: str):
    """Print a message."""
    print(message)


@dsl.pipeline(
    name='Image classification',
    description='Image classification pipeline'
)
def pipeline_image_classification(
    dataset: str,
    train_val_ratio: str = "0.6:0.2",
    image_size: int = 224,
    num_epochs: int = 3,
    learning_rate: float = 0.001,
    batch_size: int = 4,
    freeze_backbone: bool = True,
    model_valid_metric_name: str = "accuracy",
    model_valid_metric_threshold: float = 0.8,
    deploy_endpoint="http://107.120.70.138:8000/register_model"
):
    """Pipeline steps"""

    operations = {}
    operations['preprocess'] = image_prepare_op(
        raw_dataset_path=dataset,
        train_val_ratio=train_val_ratio,
        max_image_size=image_size
    )
    operations['preprocess'].execution_options.caching_strategy.max_cache_staleness = "P0D"

    operations['train'] = train_op(
        dataset=operations['preprocess'].outputs["prepared_data"],
        image_size=image_size,
        num_epochs=num_epochs,
        learning_rate=learning_rate,
        batch_size=batch_size,
        freeze_backbone=freeze_backbone
    )
    operations['train'].set_cpu_request("2")
    operations['train'].set_memory_request("5G")
    operations['train'].set_cpu_limit("10")
    operations['train'].set_memory_limit("30G")
    operations['train'].set_gpu_limit(1)  # Support GPU
    operations['train'].after(operations['preprocess'])
    operations['train'].execution_options.caching_strategy.max_cache_staleness = "P0D"

    operations['evaluate'] = eval_op(
        dataset=operations['preprocess'].outputs["prepared_data"],
        model=operations['train'].outputs["output_model"],
        metrics="accuracy"
    )
    operations['evaluate'].set_cpu_request("1")
    operations['evaluate'].set_memory_request("5G")
    operations['evaluate'].set_cpu_limit("10")
    operations['evaluate'].set_gpu_limit(1) # Support GPU
    operations['evaluate'].set_memory_limit("30G")
    operations['evaluate'].after(operations['train'])
    operations['evaluate'].execution_options.caching_strategy.max_cache_staleness = "P0D"

    operations['validate_model'] = model_valid_op(
        eval_result=operations['evaluate'].outputs["eval_result"],
        metric_name=model_valid_metric_name,
        metric_threshold=model_valid_metric_threshold
    )
    operations['validate_model'].after(operations['evaluate'])
    operations['validate_model'].execution_options.caching_strategy.max_cache_staleness = "P0D"

    with dsl.Condition(operations['validate_model'].outputs["is_valid_model"] == True, name="model_quality_is_good_enough"):
        operations['convert_model'] = model_convert_op(
            input_model=operations['train'].outputs["output_model"],
            input_format="tf",
            output_format="onnx"
        )
        operations['convert_model'].after(operations['validate_model'])
        operations['convert_model'].execution_options.caching_strategy.max_cache_staleness = "P0D"

        operations['deploy_model'] = model_deploy_op(
            trained_model=operations['convert_model'].outputs["output_model"],
            deploy_endpoint=deploy_endpoint
        )
        operations['deploy_model'].after(operations['convert_model'])
        operations['deploy_model'].execution_options.caching_strategy.max_cache_staleness = "P0D"
    with dsl.Condition(operations['validate_model'].outputs["is_valid_model"] == False, name="model_quality_is_lower_than_expected"):
        print_op("Model is not good enough").after(
            operations['validate_model'])


if __name__ == '__main__':
    compiler.Compiler().compile(pipeline_image_classification, __file__ + '.tar.gz')
