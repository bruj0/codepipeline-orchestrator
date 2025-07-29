# Terraform Infrastructure Management

This repository contains Terraform configuration for provisioning and managing the cloud infrastructure for a CD pipeline to ECS.

## Infrastructure Architecture

Below is a diagram of the AWS services and workflow used in this infrastructure:

```mermaid
graph TB
    subgraph "CI/CD Pipeline"
        S3Source[S3 Bucket - Source Code] -->|Source Stage| CodePipeline
        CodePipeline -->|Build Stage| CodeBuild
        CodeBuild -->|Generate Artifacts| ArtifactS3[S3 Bucket - Artifacts]
        CodePipeline -->|Deploy Stage| CodeDeploy
        ArtifactS3 -->|Provide Task Definition & AppSpec| CodeDeploy
    end

    subgraph "Compute Resources"
        ECSCluster[ECS Cluster]
        ECSService[ECS Service]
        TaskDef[ECS Task Definition]
        
        CodeDeploy -->|Blue/Green Deployment| ECSService
        ECSService --> TaskDef
        TaskDef -->|Pull Image| ECR
        ECSCluster --> ECSService
    end

    subgraph "Networking"
        ALB[Application Load Balancer]
        BlueGroup[Target Group - Blue]
        GreenGroup[Target Group - Green]
        
        ALB -->|Traffic Routing| BlueGroup
        ALB -->|Traffic Routing| GreenGroup
        BlueGroup --> ECSService
        GreenGroup --> ECSService
    end

    subgraph "IAM & Security"
        CodeBuildRole[CodeBuild Role]
        CodePipelineRole[CodePipeline Role]
        CodeDeployRole[CodeDeploy Role]
        ECSTaskRole[ECS Task Role]
        ECSExecutionRole[ECS Task Execution Role]
        
        CodeBuild --> CodeBuildRole
        CodePipeline --> CodePipelineRole
        CodeDeploy --> CodeDeployRole
        ECSService --> ECSTaskRole
        ECSService --> ECSExecutionRole
    end

    subgraph "Logging & Monitoring"
        CloudWatchLogs[CloudWatch Logs]
        
        ECSService -->|Log Output| CloudWatchLogs
    end

    User[External User] -->|HTTP Request| ALB
```

## AWS CodePipeline and CodeDeploy Integration

The infrastructure includes a fully automated CI/CD pipeline using AWS CodePipeline and CodeDeploy, designed specifically for blue/green deployments to Amazon ECS.

### CodePipeline Workflow

1. **Source Stage**: 
   - CodePipeline monitors an S3 bucket for new source code archives (`source.zip`)
   - When a new file is detected, the pipeline automatically triggers
   - Source artifacts are downloaded and passed to the next stage

2. **Build Stage**:
   - AWS CodeBuild executes the build process defined in `buildspecs/build_stage.yml`
   - The script processes `component_manifest.yaml` using `generate_deployment_files.py`
   - Generates deployment artifacts: `appspec.yaml` and `taskdef.json`
   - These critical files instruct CodeDeploy how to perform the deployment
   - All artifacts are stored in the pipeline's S3 bucket for the next stage

3. **Deploy Stage**:
   - CodePipeline triggers AWS CodeDeploy with the build artifacts
   - CodeDeploy reads `appspec.yaml` and `taskdef.json` for deployment instructions
   - Executes a blue/green deployment to ECS

### CodeDeploy Blue/Green Process

AWS CodeDeploy manages ECS deployments using the following sequence:

1. **Task Definition Registration**:
   - CodeDeploy takes the `taskdef.json` and registers a new revision of the task definition
   - The `<TASK_DEFINITION>` placeholder in `appspec.yaml` is automatically replaced with the new task definition ARN

2. **Green Environment Creation**:
   - Creates a new set of tasks (Green environment) using the updated task definition
   - These tasks run alongside the existing production tasks (Blue environment)
   - Green tasks are registered with the Green target group

3. **Testing Phase**:
   - Optional validation tests can run against the Green environment
   - The application can be tested before receiving production traffic
   - If tests fail, the deployment is automatically rolled back

4. **Traffic Shifting**:
   - If validation passes, traffic is shifted from Blue to Green environment
   - The ALB listener rule is updated to route traffic to the Green target group
   - Traffic shift can be immediate or gradual based on configuration

5. **Deployment Completion**:
   - If deployment succeeds, the original Blue tasks are terminated after 5 minutes (configured in `termination_wait_time_in_minutes`)
   - If deployment fails, traffic remains with Blue and Green is terminated

### IAM Role Configuration

The integration relies on several IAM roles with specific permissions:

1. **CodePipeline Role**: 
   - Allows CodePipeline to interact with S3, CodeBuild, and CodeDeploy
   - Includes permissions to pass artifacts between stages

2. **CodeBuild Role**:
   - Permits access to S3 for retrieving source code and storing artifacts
   - Includes permissions for ECR to push Docker images
   - Allows logging to CloudWatch Logs

3. **CodeDeploy Role**:
   - Grants permissions to perform deployments to ECS
   - Includes capability to modify target groups and adjust traffic routing
   - Uses the AWS managed policy `AWSCodeDeployRoleForECS`

### Configuration Files

1. **appspec.yaml**: 
   - Defines the ECS service to update
   - Specifies the container name and port for routing
   - Generated dynamically based on component manifest

2. **taskdef.json**: 
   - Defines the container configuration
   - Includes environment variables, resource limits, and networking settings
   - References the Docker image from ECR
   - Generated dynamically based on component manifest

## AWS S3 Backend Setup

This project uses AWS S3 as the backend for Terraform state management. This provides:
- Centralized state storage
- State locking with DynamoDB
- Encryption for sensitive data
- Support for team collaboration

### Prerequisites

1. AWS account with appropriate permissions
2. S3 bucket for state storage
3. DynamoDB table for state locking

### Creating Backend Resources

Before you can use the S3 backend, you'll need to create the S3 bucket and DynamoDB table:

```bash
aws s3api create-bucket \
  --bucket tfstate-swift-poc \
  --region eu-central-1 \
  --create-bucket-configuration LocationConstraint=eu-central-1

aws s3api put-bucket-versioning \
  --bucket tfstate-swift-poc \
  --versioning-configuration Status=Enabled

aws s3api put-bucket-encryption \
  --bucket tfstate-swift-poc \
  --server-side-encryption-configuration '{
    "Rules": [
      {
        "ApplyServerSideEncryptionByDefault": {
          "SSEAlgorithm": "AES256"
        }
      }
    ]
  }'

aws dynamodb create-table \
  --table-name terraform-lock-swift-poc \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST
```


## Environment-Specific Configuration

The `environments/` directory contains configuration for different environments:

- `dev/`: Development environment
- `prod/`: Production environment

To use a specific environment:

```bash
terraform plan -var-file=environments/dev/terraform.tfvars 
```
