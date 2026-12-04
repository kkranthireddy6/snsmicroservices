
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
                    where python
                    python --version
                    python -m pip --version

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
