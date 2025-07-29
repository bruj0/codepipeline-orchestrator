import boto3
import yaml
import os
import time
import datetime
import sys
import zipfile
import shutil
from pathlib import Path

class Agent:
    def __init__(self, s3_bucket, codepipeline_name):
        self.s3_bucket = s3_bucket
        self.codepipeline_name = codepipeline_name
        self.s3_client = boto3.client('s3')
        self.codepipeline_client = boto3.client('codepipeline')
        self.codebuild_client = boto3.client('codebuild')
        self.logs_client = boto3.client('logs')

    def upload_component_manifest(self, manifest_file_path):
        # Define zip file path
        zip_file_path = "source.zip"
        
        # Check if the zip file already exists
        if not os.path.exists(zip_file_path):
            print(f"Creating {zip_file_path}...")
            
            # Create a zip file
            with zipfile.ZipFile(zip_file_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # Add the component manifest to the root of the zip
                manifest_filename = os.path.basename(manifest_file_path)
                # Use the full manifest_file_path here, not just the basename
                print(f"Adding {manifest_file_path} to {manifest_filename}")
                zipf.write(manifest_file_path, manifest_filename)
                
                # Add the scripts directory if it exists
                scripts_dir = os.path.join(os.path.dirname(manifest_file_path), "scripts")
                if os.path.exists(scripts_dir) and os.path.isdir(scripts_dir):
                    for root, dirs, files in os.walk(scripts_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            # Calculate the archive path relative to the scripts directory parent
                            arcname = os.path.relpath(file_path, os.path.dirname(scripts_dir))
                            zipf.write(file_path, arcname)
                
                # Add the buildspecs directory if it exists
                buildspecs_dir = os.path.join(os.path.dirname(manifest_file_path), "buildspecs")
                if os.path.exists(buildspecs_dir) and os.path.isdir(buildspecs_dir):
                    for root, dirs, files in os.walk(buildspecs_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            # Calculate the archive path relative to the buildspecs directory parent
                            arcname = os.path.relpath(file_path, os.path.dirname(buildspecs_dir))
                            zipf.write(file_path, arcname)
            print(f"{zip_file_path} created successfully.")
        else:
            print(f"{zip_file_path} already exists, using existing file.")
        #return
        # Upload the zip file to S3
        self.s3_client.upload_file(zip_file_path, self.s3_bucket, os.path.basename(zip_file_path))
        print(f"Uploaded {zip_file_path} to S3 bucket {self.s3_bucket}")
        
        # Clean up - remove the temporary zip file (commented out as per updated file)
        # os.remove(zip_file_path)
        

        execution_id = self.get_codepipeline_execution_id()
        
        # Monitor pipeline execution
        self.monitor_pipeline_execution(execution_id)

    def get_codepipeline_execution_id(self):
        # Get the most recent execution ID before we expect a new one to start
        previous_executions = self.codepipeline_client.list_pipeline_executions(
            pipelineName=self.codepipeline_name,
            maxResults=1
        )
        
        most_recent_id = None
        if previous_executions.get('pipelineExecutionSummaries'):
            most_recent_id = previous_executions['pipelineExecutionSummaries'][0].get('pipelineExecutionId')
        
        print(f"Waiting for new pipeline execution to start...")
        print(f"Previous execution ID: {most_recent_id}")
        
        # Poll for new executions
        max_attempts = 30
        attempt = 0
        execution_id = None
        
        while attempt < max_attempts:
            current_executions = self.codepipeline_client.list_pipeline_executions(
                pipelineName=self.codepipeline_name,
                maxResults=1
            )
            
            if current_executions.get('pipelineExecutionSummaries'):
                current_id = current_executions['pipelineExecutionSummaries'][0].get('pipelineExecutionId')
                if current_id != most_recent_id:
                    execution_id = current_id
                    break
            
            time.sleep(10)
            attempt += 1
            if attempt % 3 == 0:
                print(f"Still waiting for pipeline execution to start... (attempt {attempt}/{max_attempts})")
        
        if execution_id:
            print(f"Detected new pipeline execution. Execution ID: {execution_id}")
            return execution_id
        else:
            print(f"No new pipeline execution detected after {max_attempts} attempts")
            sys.exit(1)

    def monitor_pipeline_execution(self, execution_id):
        """
        Monitor the pipeline execution and show status updates until completion
        """
        print("\nMonitoring pipeline execution...")
        print("=" * 80)
        
        previous_state = None
        codebuild_projects = {}  # To store CodeBuild project names by action name
        
        while True:
            # Get pipeline state
            pipeline_execution = self.get_pipeline_execution(execution_id)
            if not pipeline_execution:
                print("Pipeline execution not found. Exiting monitoring.")
                return
            
            current_state = pipeline_execution.get('status')
            
            # If state changed, print the new state
            if current_state != previous_state:
                timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                print(f"\n[{timestamp}] Pipeline status: {current_state}")
                previous_state = current_state
            
            # Get detailed state information for each stage
            state_response = self.codepipeline_client.get_pipeline_state(name=self.codepipeline_name)
            
            if 'stageStates' in state_response:
                self.print_stage_states(state_response['stageStates'], codebuild_projects)
                
                # Check for any manual approval actions waiting
                for stage in state_response['stageStates']:
                    if 'actionStates' in stage:
                        for action in stage['actionStates']:
                            action_name = action.get('actionName', 'Unknown')
                            action_execution = action.get('latestExecution', {})
                            action_status = action_execution.get('status', 'Not started')
                            
                            # Check if this is an approval action that's waiting for input
                            if action_status == 'InProgress' and 'token' in action_execution:
                                # This is likely a manual approval action
                                approval_token = action_execution.get('token')
                                stage_name = stage.get('stageName', 'Unknown')
                                
                                print(f"\n❗ Manual approval detected at stage '{stage_name}', action '{action_name}'")
                                print(f"Current pipeline progress summary:")
                                self.print_pipeline_summary(state_response['stageStates'])
                                print(f"\nAutomatically approving the manual approval step...")
                                
                                # Approve the action
                                try:
                                    self.codepipeline_client.put_approval_result(
                                        pipelineName=self.codepipeline_name,
                                        stageName=stage_name,
                                        actionName=action_name,
                                        result={
                                            'summary': 'Automatically approved by agent',
                                            'status': 'Approved'
                                        },
                                        token=approval_token
                                    )
                                    print(f"✅ Successfully approved '{action_name}' in stage '{stage_name}'")
                                except Exception as e:
                                    print(f"Error approving action: {str(e)}")
            
            # If pipeline has succeeded or failed, break the loop
            if current_state in ['SUCCEEDED', 'FAILED', 'STOPPED']:
                print(f"\nPipeline execution {current_state.lower()}.")
                break
                
            # Wait before checking again
            time.sleep(30)
    
    def print_pipeline_summary(self, stage_states):
        """Print a summary of the current pipeline state"""
        print("\nPipeline execution summary:")
        print("-" * 50)
        for stage in stage_states:
            stage_name = stage.get('stageName', 'Unknown')
            stage_status = stage.get('latestExecution', {}).get('status', 'Not started')
            
            status_symbol = "✅" if stage_status == 'Succeeded' else "⏳" if stage_status == 'InProgress' else "⏹️"
            print(f"{status_symbol} {stage_name}: {stage_status}")
            
            if 'actionStates' in stage:
                for action in stage['actionStates']:
                    action_name = action.get('actionName', 'Unknown')
                    action_status = action.get('latestExecution', {}).get('status', 'Not started')
                    action_symbol = "✅" if action_status == 'Succeeded' else "⏳" if action_status == 'InProgress' else "⏹️"
                    print(f"   {action_symbol} {action_name}: {action_status}")
        print("-" * 50)

    def get_pipeline_execution(self, execution_id):
        """Get details about a pipeline execution"""
        try:
            response = self.codepipeline_client.get_pipeline_execution(
                pipelineName=self.codepipeline_name,
                pipelineExecutionId=execution_id
            )
            return response.get('pipelineExecution', {})
        except Exception as e:
            print(f"Error getting pipeline execution: {str(e)}")
            return None

    def print_stage_states(self, stage_states, codebuild_projects):
        """Print the current state of all stages and actions in the pipeline"""
        for stage in stage_states:
            stage_name = stage.get('stageName', 'Unknown')
            stage_status = stage.get('latestExecution', {}).get('status', 'Not started')
            
            print(f"\n> Stage: {stage_name} - Status: {stage_status}")
            
            if 'actionStates' in stage:
                for action in stage['actionStates']:
                    action_name = action.get('actionName', 'Unknown')
                    action_execution = action.get('latestExecution', {})
                    action_status = action_execution.get('status', 'Not started')
                    
                    print(f"  - Action: {action_name} - Status: {action_status}")
                    
                    # If this is a CodeBuild action and it's in progress or just completed, show logs
                    if 'provider' in action.get('actionName', '').lower() or action_name.lower() in ('build', 'test'):
                        if action_status in ['InProgress', 'Succeeded', 'Failed']:
                            # Extract CodeBuild project name and build ID if available
                            if action_status != 'InProgress' or action_name not in codebuild_projects:
                                project_and_build = self.get_codebuild_info_from_action(action_execution)
                                if project_and_build:
                                    codebuild_projects[action_name] = project_and_build
                            
                            # Show logs for this build
                            if action_name in codebuild_projects:
                                project_name, build_id = codebuild_projects[action_name]
                                self.show_codebuild_logs(project_name, build_id)

    def get_codebuild_info_from_action(self, action_execution):
        """Extract CodeBuild project name and build ID from action execution data"""
        if 'externalExecutionId' in action_execution:
            build_id = action_execution['externalExecutionId']
            
            try:
                # Get build details to find project name
                build = self.codebuild_client.batch_get_builds(ids=[build_id])
                if build['builds'] and len(build['builds']) > 0:
                    project_name = build['builds'][0]['projectName']
                    return (project_name, build_id)
            except Exception as e:
                print(f"Error getting CodeBuild info: {str(e)}")
        
        return None

    def show_codebuild_logs(self, project_name, build_id):
        """Show logs for a CodeBuild build"""
        try:
            # Get build details to determine log group and stream
            build = self.codebuild_client.batch_get_builds(ids=[build_id])
            if not build['builds'] or len(build['builds']) == 0:
                return
                
            build_info = build['builds'][0]
            log_group = build_info.get('logs', {}).get('groupName')
            log_stream = build_info.get('logs', {}).get('streamName')
            
            if not log_group or not log_stream:
                return
                
            # Get logs from CloudWatch
            print(f"\n    CodeBuild logs for project {project_name}, build {build_id}:")
            print(f"    Log group: {log_group}, Log stream: {log_stream}")
            print("    ----------------------------------------")
            
            next_token = None
            while True:
                if next_token:
                    log_events = self.logs_client.get_log_events(
                        logGroupName=log_group,
                        logStreamName=log_stream,
                        startFromHead=True,
                        nextToken=next_token
                    )
                else:
                    log_events = self.logs_client.get_log_events(
                        logGroupName=log_group,
                        logStreamName=log_stream,
                        startFromHead=True
                    )
                
                for event in log_events['events']:
                    timestamp = datetime.datetime.fromtimestamp(event['timestamp']/1000.0).strftime('%H:%M:%S')
                    print(f"    [{timestamp}] {event['message']}")
                
                if next_token == log_events.get('nextForwardToken'):
                    break
                
                next_token = log_events.get('nextForwardToken')
                
        except Exception as e:
            print(f"    Error retrieving CodeBuild logs: {str(e)}")
        
        print("    ----------------------------------------")

def main():
    # Parse command-line arguments if provided, otherwise use defaults
    s3_bucket = sys.argv[1] if len(sys.argv) > 1 else "swift-poc-artifact-bucket"
    codepipeline_name = sys.argv[2] if len(sys.argv) > 2 else "swift-poc-pipeline"
    manifest_file_path = sys.argv[3] if len(sys.argv) > 3 else None
    
    if not manifest_file_path:
        print("Usage: python agent.py [s3_bucket] [codepipeline_name] [manifest_file_path]")
        print("Missing manifest file path. Exiting.")
        sys.exit(1)
    
    agent = Agent(s3_bucket, codepipeline_name)
    agent.upload_component_manifest(manifest_file_path)

if __name__ == "__main__":
    main()