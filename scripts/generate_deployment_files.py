#!/usr/bin/env python3

import yaml
import json
import os
import sys
from jinja2 import Template

def main():
    print("Starting deployment files generation...")
    
    # Define paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    templates_dir = os.path.join(os.path.dirname(script_dir), "scripts/templates")
    
    # Read the component manifest
    manifest_path = os.path.join(os.getcwd(), 'component_manifest.yaml')
    if not os.path.exists(manifest_path):
        print(f"Error: Component manifest not found at {manifest_path}")
        sys.exit(1)
        
    with open(manifest_path, 'r') as f:
        manifest = yaml.safe_load(f)
    
    print('Component Manifest loaded')
    
    # Extract relevant information from manifest based on new structure
    artifact = manifest.get('artifact', {})
    component_name = artifact.get('name', 'default-component')
    component_version = artifact.get('version', 'latest')
    
    # Use component version in the image tag if available
    image_repository = artifact.get('repository', '')
    if ':' not in image_repository and component_version:
        image = f"{image_repository}:{component_version}"
    else:
        image = image_repository or f"{component_name}-image"
    
    deployment = artifact.get('deployment', {})
    ecs_service_name = deployment.get('service', 'default-service')
    ecs_cluster_name = deployment.get('cluster', 'default-cluster')
    ecs_task_definition = deployment.get('task_definition', 'default-task-def')
    desired_count = deployment.get('desired_count', 1)
    
    # Default container settings if not specified
    container_port = 3000
    host_port = 3000
    # Use component name as container name
    container_name = component_name
    # Use component name and version in task family if task definition not specified
    task_family = ecs_task_definition or f"{component_name}-{component_version}"
    
    # Read the appspec template
    appspec_template_path = os.path.join(templates_dir, 'appspec.template.yaml')
    print(f"appspec_template_path: {appspec_template_path}")
    with open(appspec_template_path, 'r') as f:
        appspec_template = Template(f.read())
    
    # Populate the appspec template
    appspec_content = appspec_template.render(
        container_name=container_name,
        container_port=container_port
    )
    
    # Write the populated appspec
    with open('appspec.yaml', 'w') as f:
        f.write(appspec_content)
    
    print('Created appspec.yaml')
    
    # Read the taskdef template
    taskdef_template_path = os.path.join(templates_dir, 'taskdef.template.json')
    if not os.path.exists(taskdef_template_path):
        taskdef_template_path = os.path.join(os.getcwd(), 'taskdef.template.json')
        
    with open(taskdef_template_path, 'r') as f:
        taskdef_template = Template(f.read())
    
    # Get AWS account ID and region from environment
    aws_account_id = os.environ.get('AWS_ACCOUNT_ID', '351334432989')  # Default for testing
    aws_region = 'eu-central-1'
    
    # Environment variables from manifest
    env_variables = artifact.get('environment', {}).get('variables', {})
    
    # Populate the taskdef template with component name and version
    taskdef_content = taskdef_template.render(
        aws_account_id=aws_account_id,
        container_name=container_name,
        image=image,
        host_port=host_port,
        container_port=container_port,
        task_family=task_family,
        aws_region=aws_region,
        env_variables=env_variables,
        component_name=component_name,
        component_version=component_version
    )
    
    # Write the populated taskdef
    with open('taskdef.json', 'w') as f:
        f.write(taskdef_content)
    
    print('Created taskdef.json')

if __name__ == "__main__":
    main()
