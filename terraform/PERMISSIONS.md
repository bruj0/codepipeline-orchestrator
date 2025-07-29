# AWS IAM Permissions for Terraform Infrastructure

This document outlines the comprehensive AWS IAM permissions required to create and manage all resources defined in the Terraform configuration files (`main.tf` and `vpc.tf`).

## Overview

The infrastructure creates a complete CI/CD pipeline with blue/green deployment capabilities using AWS services including ECS Fargate, CodePipeline, CodeBuild, CodeDeploy, Application Load Balancer, and supporting networking components.

## Required AWS IAM Permissions

### 1. VPC and Networking Services

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ec2:CreateVpc",
        "ec2:DeleteVpc",
        "ec2:DescribeVpcs",
        "ec2:ModifyVpcAttribute",
        "ec2:CreateSubnet",
        "ec2:DeleteSubnet",
        "ec2:DescribeSubnets",
        "ec2:ModifySubnetAttribute",
        "ec2:CreateInternetGateway",
        "ec2:DeleteInternetGateway",
        "ec2:DescribeInternetGateways",
        "ec2:AttachInternetGateway",
        "ec2:DetachInternetGateway",
        "ec2:CreateRouteTable",
        "ec2:DeleteRouteTable",
        "ec2:DescribeRouteTables",
        "ec2:CreateRoute",
        "ec2:DeleteRoute",
        "ec2:AssociateRouteTable",
        "ec2:DisassociateRouteTable",
        "ec2:AllocateAddress",
        "ec2:ReleaseAddress",
        "ec2:DescribeAddresses",
        "ec2:CreateNatGateway",
        "ec2:DeleteNatGateway",
        "ec2:DescribeNatGateways",
        "ec2:CreateSecurityGroup",
        "ec2:DeleteSecurityGroup",
        "ec2:DescribeSecurityGroups",
        "ec2:AuthorizeSecurityGroupIngress",
        "ec2:AuthorizeSecurityGroupEgress",
        "ec2:RevokeSecurityGroupIngress",
        "ec2:RevokeSecurityGroupEgress",
        "ec2:CreateTags",
        "ec2:DeleteTags",
        "ec2:DescribeTags"
      ],
      "Resource": "*"
    }
  ]
}
```

### 2. S3 Storage Services

```json
{
  "Effect": "Allow",
  "Action": [
    "s3:CreateBucket",
    "s3:DeleteBucket",
    "s3:ListBucket",
    "s3:GetBucketVersioning",
    "s3:PutBucketVersioning",
    "s3:GetBucketAcl",
    "s3:PutBucketAcl",
    "s3:GetBucketPolicy",
    "s3:PutBucketPolicy",
    "s3:DeleteBucketPolicy",
    "s3:GetBucketLocation",
    "s3:PutObject",
    "s3:DeleteObject",
    "s3:GetObject",
    "s3:GetObjectVersion",
    "s3:PutBucketTagging",
    "s3:GetBucketTagging"
  ],
  "Resource": "*"
}
```

### 3. Elastic Container Registry (ECR)

```json
{
  "Effect": "Allow",
  "Action": [
    "ecr:CreateRepository",
    "ecr:DeleteRepository",
    "ecr:DescribeRepositories",
    "ecr:PutRepositoryPolicy",
    "ecr:DeleteRepositoryPolicy",
    "ecr:GetRepositoryPolicy",
    "ecr:TagResource",
    "ecr:UntagResource",
    "ecr:ListTagsForResource",
    "ecr:GetAuthorizationToken",
    "ecr:BatchCheckLayerAvailability",
    "ecr:GetDownloadUrlForLayer",
    "ecr:BatchGetImage",
    "ecr:InitiateLayerUpload",
    "ecr:UploadLayerPart",
    "ecr:CompleteLayerUpload",
    "ecr:PutImage"
  ],
  "Resource": "*"
}
```

### 4. CodeBuild Service

```json
{
  "Effect": "Allow",
  "Action": [
    "codebuild:CreateProject",
    "codebuild:DeleteProject",
    "codebuild:UpdateProject",
    "codebuild:BatchGetProjects",
    "codebuild:ListProjects",
    "codebuild:BatchGetBuilds",
    "codebuild:StartBuild",
    "codebuild:StopBuild",
    "codebuild:ListBuilds",
    "codebuild:BatchGetBuildBatches",
    "codebuild:StartBuildBatch"
  ],
  "Resource": "*"
}
```

### 5. CodePipeline Service

```json
{
  "Effect": "Allow",
  "Action": [
    "codepipeline:CreatePipeline",
    "codepipeline:DeletePipeline",
    "codepipeline:UpdatePipeline",
    "codepipeline:GetPipeline",
    "codepipeline:GetPipelineExecution",
    "codepipeline:GetPipelineState",
    "codepipeline:ListPipelines",
    "codepipeline:StartPipelineExecution",
    "codepipeline:StopPipelineExecution",
    "codepipeline:TagResource",
    "codepipeline:UntagResource"
  ],
  "Resource": "*"
}
```

### 6. CodeDeploy Service

```json
{
  "Effect": "Allow",
  "Action": [
    "codedeploy:CreateApplication",
    "codedeploy:DeleteApplication",
    "codedeploy:GetApplication",
    "codedeploy:ListApplications",
    "codedeploy:CreateDeploymentGroup",
    "codedeploy:DeleteDeploymentGroup",
    "codedeploy:GetDeploymentGroup",
    "codedeploy:ListDeploymentGroups",
    "codedeploy:UpdateDeploymentGroup",
    "codedeploy:CreateDeployment",
    "codedeploy:GetDeployment",
    "codedeploy:ListDeployments",
    "codedeploy:StopDeployment",
    "codedeploy:GetDeploymentConfig",
    "codedeploy:ListDeploymentConfigs",
    "codedeploy:GetApplicationRevision",
    "codedeploy:RegisterApplicationRevision"
  ],
  "Resource": "*"
}
```

### 7. Elastic Container Service (ECS)

```json
{
  "Effect": "Allow",
  "Action": [
    "ecs:CreateCluster",
    "ecs:DeleteCluster",
    "ecs:DescribeClusters",
    "ecs:CreateService",
    "ecs:DeleteService",
    "ecs:UpdateService",
    "ecs:DescribeServices",
    "ecs:RegisterTaskDefinition",
    "ecs:DeregisterTaskDefinition",
    "ecs:DescribeTaskDefinition",
    "ecs:ListTaskDefinitions",
    "ecs:ListTasks",
    "ecs:DescribeTasks",
    "ecs:TagResource",
    "ecs:UntagResource",
    "ecs:ListTagsForResource"
  ],
  "Resource": "*"
}
```

### 8. Elastic Load Balancing (ALB)

```json
{
  "Effect": "Allow",
  "Action": [
    "elasticloadbalancing:CreateLoadBalancer",
    "elasticloadbalancing:DeleteLoadBalancer",
    "elasticloadbalancing:DescribeLoadBalancers",
    "elasticloadbalancing:ModifyLoadBalancerAttributes",
    "elasticloadbalancing:CreateTargetGroup",
    "elasticloadbalancing:DeleteTargetGroup",
    "elasticloadbalancing:DescribeTargetGroups",
    "elasticloadbalancing:ModifyTargetGroup",
    "elasticloadbalancing:ModifyTargetGroupAttributes",
    "elasticloadbalancing:CreateListener",
    "elasticloadbalancing:DeleteListener",
    "elasticloadbalancing:DescribeListeners",
    "elasticloadbalancing:ModifyListener",
    "elasticloadbalancing:CreateRule",
    "elasticloadbalancing:DeleteRule",
    "elasticloadbalancing:DescribeRules",
    "elasticloadbalancing:ModifyRule",
    "elasticloadbalancing:AddTags",
    "elasticloadbalancing:RemoveTags",
    "elasticloadbalancing:DescribeTags"
  ],
  "Resource": "*"
}
```

### 9. IAM Roles and Policies

```json
{
  "Effect": "Allow",
  "Action": [
    "iam:CreateRole",
    "iam:DeleteRole",
    "iam:GetRole",
    "iam:ListRoles",
    "iam:UpdateRole",
    "iam:CreatePolicy",
    "iam:DeletePolicy",
    "iam:GetPolicy",
    "iam:ListPolicies",
    "iam:GetPolicyVersion",
    "iam:ListPolicyVersions",
    "iam:CreatePolicyVersion",
    "iam:DeletePolicyVersion",
    "iam:AttachRolePolicy",
    "iam:DetachRolePolicy",
    "iam:ListAttachedRolePolicies",
    "iam:PutRolePolicy",
    "iam:DeleteRolePolicy",
    "iam:GetRolePolicy",
    "iam:ListRolePolicies",
    "iam:PassRole",
    "iam:TagRole",
    "iam:UntagRole",
    "iam:ListRoleTags"
  ],
  "Resource": "*"
}
```

### 10. CloudWatch Logs

```json
{
  "Effect": "Allow",
  "Action": [
    "logs:CreateLogGroup",
    "logs:DeleteLogGroup",
    "logs:DescribeLogGroups",
    "logs:PutRetentionPolicy",
    "logs:DeleteRetentionPolicy",
    "logs:CreateLogStream",
    "logs:DeleteLogStream",
    "logs:DescribeLogStreams",
    "logs:PutLogEvents",
    "logs:TagLogGroup",
    "logs:UntagLogGroup"
  ],
  "Resource": "*"
}
```

### 11. Additional Auto Scaling (for ECS/Fargate)

```json
{
  "Effect": "Allow",
  "Action": [
    "application-autoscaling:RegisterScalableTarget",
    "application-autoscaling:DeregisterScalableTarget",
    "application-autoscaling:DescribeScalableTargets",
    "application-autoscaling:PutScalingPolicy",
    "application-autoscaling:DeleteScalingPolicy",
    "application-autoscaling:DescribeScalingPolicies"
  ],
  "Resource": "*"
}
```

## Complete IAM Policy Document

Here's a complete IAM policy that combines all the above permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ec2:*",
        "s3:*",
        "ecr:*",
        "codebuild:*",
        "codepipeline:*",
        "codedeploy:*",
        "ecs:*",
        "elasticloadbalancing:*",
        "iam:*",
        "logs:*",
        "application-autoscaling:*"
      ],
      "Resource": "*"
    }
  ]
}
```

## AWS Managed Policies (Alternative)

Instead of creating a custom policy, you can attach these AWS managed policies to your user/role:

- `AmazonEC2FullAccess`
- `AmazonS3FullAccess`
- `AmazonECS_FullAccess`
- `AWSCodeBuildAdminAccess`
- `AWSCodePipelineFullAccess`
- `AWSCodeDeployFullAccess`
- `ElasticLoadBalancingFullAccess`
- `CloudWatchLogsFullAccess`
- `IAMFullAccess`

## Resources Created by Terraform

The Terraform configuration creates the following AWS resources:

### Networking
- 1 VPC with DNS support and hostnames enabled
- 2 Public subnets across different AZs
- 2 Private subnets across different AZs
- 1 Internet Gateway
- 1 NAT Gateway (optional, controlled by variable)
- Route tables for public and private subnets
- Elastic IP for NAT Gateway
- 2 Security groups (ECS tasks and ALB)

### Storage and Container Registry
- 1 S3 bucket for artifacts with private ACL
- 1 S3 bucket object (scripts directory)
- 1 ECR repository for container images

### CI/CD Pipeline
- 1 CodeBuild project
- 1 CodePipeline with 3 stages (Source, Build, Deploy)
- 1 CodeDeploy application for ECS
- 1 CodeDeploy deployment group with blue/green configuration

### Container Services
- 1 ECS cluster
- 1 ECS service with Fargate launch type
- 1 ECS task definition
- Blue/green target groups for load balancing

### Load Balancing
- 1 Application Load Balancer
- 3 Target groups (main, blue, green)
- 1 ALB listener on port 80

### IAM Roles and Policies
- CodeDeploy service role with attached policy
- ECS execution role with attached policies
- ECS task role
- CodeBuild service role with custom policy
- CodePipeline service role with comprehensive custom policy

### Logging
- 1 CloudWatch log group for ECS tasks

## Security Considerations

1. **Principle of Least Privilege**: The provided policies are comprehensive for development/testing. For production, consider restricting permissions to specific resources.

2. **Resource-Specific Permissions**: Some permissions can be restricted to specific ARNs instead of using wildcards.

3. **Cross-Service Permissions**: The CodePipeline role includes permissions to interact with CodeBuild, CodeDeploy, ECS, and ELB services.

4. **PassRole Permission**: Required for services to assume other roles (e.g., CodePipeline passing roles to CodeDeploy and ECS).

## Usage

1. Create an IAM user or role with the above permissions
2. Configure AWS CLI with the credentials
3. Run `terraform init`, `terraform plan`, and `terraform apply`

## Notes

- Some resources may require additional permissions if you extend the configuration
- The NAT Gateway creation is optional and controlled by the `create_nat_gateway` variable
- Blue/green deployments require specific load balancer configurations that are handled automatically
- All resources are tagged appropriately for cost tracking and management
