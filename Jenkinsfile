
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

        stage('Unit Testing') {
            steps {
                bat '''
                    python -m pytest lambdaservice1/tests/lambda_function.py
                    python -m pytest lambdaservice2/tests/lambda_function.py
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
                bat 'sam build'
            }
        }

        stage('Deploy to AWS') {
            steps {
                withCredentials([
                    [$class: 'AmazonWebServicesCredentialsBinding',
                     credentialsId: 'aws-jenkins-credentials']
                ]) {
                    bat '''
                        sam deploy --stack-name %STACK_NAME% --region %AWS_REGION% --capabilities CAPABILITY_IAM --no-confirm-changeset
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
