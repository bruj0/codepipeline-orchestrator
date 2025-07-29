# Deployment Agent

The deployment agent is a Python utility that facilitates automated deployments to AWS ECS through CodePipeline.

## Overview

The agent acts as a bridge between CDRO and the AWS CI/CD pipeline. It enables building blocks to initiate and monitor deployments without directly interacting with the AWS console.

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐     ┌─────────────┐
│  Component  │     │  Deployment  │     │  AWS Cloud   │     │   CI/CD     │
│  Manifest   ├────►│    Agent     ├────►│ (S3 Bucket)  ├────►│  Pipeline   │
└─────────────┘     └──────────────┘     └──────────────┘     └─────────────┘
```

## Features

- **Manifest Upload**: Uploads component manifest files to an S3 bucket
- **Pipeline Triggering**: Initiates AWS CodePipeline executions
- **Deployment Monitoring**: Tracks pipeline progress in real-time
- **Log Aggregation**: Collects and displays logs from multiple sources:
  - CodeBuild execution logs
  - CodeDeploy deployment logs and lifecycle events
- **Blue/Green Deployment Tracking**: Monitors ECS blue/green deployment progress including task sets and target groups

## Usage

```bash
python agent.py [s3_bucket] [codepipeline_name] [manifest_file_path]
```

### Arguments:

- `s3_bucket`: The S3 bucket where deployment artifacts are stored
- `codepipeline_name`: Name of the AWS CodePipeline to trigger
- `manifest_file_path`: Path to the component manifest file

### Example:

```bash
python agent.py swift-poc-artifact-bucket swift-poc-pipeline ./component_manifest.yaml
```

## Component Manifest

The agent expects a component manifest YAML file that follows the template structure defined in `templates/component_manifest_template.yaml`. This manifest contains all the information needed for deploying your application:

- Application metadata
- Container image details
- Environment variables
- Deployment configuration

## AWS Service Interactions

### Amazon S3

- **Purpose**: Storage for deployment artifacts and component manifests
- **Methods**:
  - `s3_client.upload_file()`: Uploads the component manifest to trigger the pipeline
- **Configuration**: Requires the name of an S3 bucket configured as a source for CodePipeline

### AWS CodePipeline

- **Purpose**: Orchestrates the CI/CD workflow
- **Methods**:
  - `start_pipeline_execution()`: Triggers a new pipeline run
  - `get_pipeline_execution()`: Retrieves execution status
  - `get_pipeline_state()`: Gets detailed state information
- **Monitoring**: The agent continuously polls the pipeline state to provide status updates

### AWS CodeBuild

- **Purpose**: Builds and processes deployment artifacts
- **Methods**:
  - `batch_get_builds()`: Retrieves information about builds
- **Integration**: The agent identifies CodeBuild projects within the pipeline

### AWS CodeDeploy

- **Purpose**: Manages ECS blue/green deployments
- **Methods**:
  - `get_deployment()`: Retrieves deployment status information
  - `list_deployment_targets()`: Gets target information for a deployment
  - `get_deployment_target()`: Retrieves detailed ECS target information
- **Monitoring**:
  - Tracks deployment lifecycle events (BeforeInstall, AfterInstall, etc.)
  - Monitors blue/green target group status and traffic routing
  - Displays deployment errors and diagnostics in case of failure

### Amazon CloudWatch Logs

- **Purpose**: Provides access to logs from CodeBuild executions
- **Methods**:
  - `get_log_events()`: Retrieves log entries from CloudWatch
- **Display**: The agent formats and displays build logs in the terminal

## Workflow

1. Developer prepares a component manifest describing the deployment
2. Agent uploads the manifest to the specified S3 bucket
3. Upload triggers the CodePipeline execution (configured with S3 as source)
4. Agent monitors pipeline progress and displays status updates
5. For CodeBuild actions, agent fetches and displays logs in real-time
6. For CodeDeploy actions, agent tracks:
   - Deployment status and application information
   - Blue/Green environment creation
   - Task set information
   - Lifecycle events and their status
   - Target group traffic routing
7. Agent reports the final deployment status (success/failure)

## Requirements

- Python 3.6+
- boto3 library
- AWS credentials configured locally
- Permissions to access:
  - S3
  - CodePipeline
  - CodeBuild
  - CodeDeploy
  - CloudWatch Logs

## Integration with Other Components

The agent works alongside:

1. **Component Manifests**: Templates defined in `agent/templates/`
2. **Build Scripts**: Located in `buildspecs/build_stage.yml`
3. **Deployment Generators**: Found in `scripts/generate_deployment_files.py`
4. **AWS Infrastructure**: Provisioned by Terraform in the `terraform/` directory

## Example Output

When monitoring a deployment, you'll see detailed progress information:

```
[2023-05-15 14:23:45] Pipeline status: InProgress

> Stage: Source - Status: Succeeded
  - Action: Source - Status: Succeeded

> Stage: Build - Status: Succeeded
  - Action: Build - Status: Succeeded

    CodeBuild logs for project my-build-project, build my-project:1a2b3c4d:
    Log group: /aws/codebuild/my-build-project, Log stream: 1a2b3c4d
    ----------------------------------------
    [14:10:15] Starting build phase
    [14:10:25] Installing dependencies
    [14:11:05] Build completed successfully
    ----------------------------------------

> Stage: Deploy - Status: InProgress
  - Action: Deploy - Status: InProgress

    CodeDeploy deployment d-A1B2C3D4E:
    Application: my-application
    Deployment Group: my-deployment-group
    Status: InProgress

    ECS Deployment ID: ecs-1a2b3c
    Task Set: ecs-task-1234 (GREEN)

    Lifecycle Events:
      BeforeInstall: SUCCEEDED (Start: 2023-05-15 14:15:30)
      Install: SUCCEEDED (Start: 2023-05-15 14:16:45)
      AfterInstall: IN_PROGRESS (Start: 2023-05-15 14:18:10)

    Target Groups:
      my-target-group-blue: ACTIVE
      my-target-group-green: INACTIVE
```