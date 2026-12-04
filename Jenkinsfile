
pipeline {
    agent any

    environment {
        AWS_REGION = 'us-east-2'
        STACK_NAME = 'snsmicroservices'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Verify Python') {
            steps {
                bat '''
                    where python
                    python --version
                    python -m pip --version
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                bat '''
                    python -m pip install pytest bandit

                    python -m pip install -r lambdaservice1/requirements.txt
                    python -m pip install -r lambdaservice2/requirements.txt
                '''
            }
        }

        stage('Security Scan') {
            steps {
                bat '''
                    python -m bandit -r lambdaservice1 lambdaservice2
                '''
            }
        }

        stage('SAM Build') {
            steps {
                bat '''
					sam build --template-file cloudformation/template.yaml
                    dir .aws-sam\\build
                    dir .aws-sam\\build\\Service1
                    dir .aws-sam\\build\\Service2
				'''
            }
        }

        stage('Cleanup ROLLBACK_FAILED Stack') {
            steps {
                withCredentials([
                    [$class: 'AmazonWebServicesCredentialsBinding',
                    credentialsId: 'aws-jenkins-credentials']
                ]) {
                    bat '''
                        @echo off
                        echo Checking CloudFormation stack status...

                        aws cloudformation list-stacks ^
                            --stack-status-filter ROLLBACK_FAILED ^
                            --region "%AWS_REGION%" ^
                            --query "StackSummaries[?StackName=='%STACK_NAME%'].StackStatus" ^
                            --output text > stack_status.txt

                        if errorlevel 1 (
                            echo ERROR: Unable to check CloudFormation stack status.
                            exit /b 1
                        )

                        set /p STACK_STATUS=<stack_status.txt

                        echo Current matching stack status: %STACK_STATUS%

                        if /I "%STACK_STATUS%"=="ROLLBACK_FAILED" (
                            echo Stack is ROLLBACK_FAILED.
                            echo Deleting CloudFormation stack...

                            aws cloudformation delete-stack ^
                                --stack-name "%STACK_NAME%" ^
                                --region "%AWS_REGION%"

                            if errorlevel 1 exit /b 1

                            echo Waiting for stack deletion to complete...

                            aws cloudformation wait stack-delete-complete ^
                                --stack-name "%STACK_NAME%" ^
                                --region "%AWS_REGION%"

                            if errorlevel 1 (
                                echo ERROR: Stack deletion did not complete.
                                exit /b 1
                            )

                            echo Stack deleted successfully.
                        ) else (
                            echo Stack not found in ROLLBACK_FAILED status.
                            echo Skipping cleanup. Pipeline will continue.
                        )

                        del stack_status.txt
                    '''
                }
            }
        }



        stage('Deploy to AWS') {
			steps {
				withCredentials([
					[$class: 'AmazonWebServicesCredentialsBinding',
					 credentialsId: 'aws-jenkins-credentials']
				]) {
					bat '''
						sam deploy ^
							--template-file .aws-sam\\build\\template.yaml ^
							--stack-name %STACK_NAME% ^
							--region %AWS_REGION% ^
							--capabilities CAPABILITY_IAM ^
                            --resolve-s3 ^
							--no-confirm-changeset
					'''
				}
			}
		}

        stage('Verify Deployment') {
            steps {
                withCredentials([
                    [$class: 'AmazonWebServicesCredentialsBinding',
                     credentialsId: 'aws-jenkins-credentials']
                ]) {
                    bat '''
                        aws lambda list-functions --region %AWS_REGION%
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'Lambda microservices deployed successfully!'
        }

        failure {
            echo 'Lambda deployment failed. Check Jenkins logs.'
        }
    }
}
