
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
                sh '''
                    python3 -m pip install -r lambdaservice1/requirements.txt
                    python3 -m pip install -r lambdaservice2/requirements.txt
                '''
            }
        }

        stage('Unit Testing') {
            steps {
                sh '''
                    python3 -m pytest lambdaservice1/tests/
                    python3 -m pytest lambdaservice2/tests/
                '''
            }
        }

        stage('Security Scan') {
            steps {
                sh '''
                    python3 -m pip install bandit
                    bandit -r lambdaservice1 lambdaservice2
                '''
            }
        }

        stage('SAM Build') {
            steps {
                sh 'sam build'
            }
        }

        stage('Deploy to AWS') {
            steps {
                withCredentials([
                    [$class: 'AmazonWebServicesCredentialsBinding',
                     credentialsId: 'aws-jenkins-credentials']
                ]) {
                    sh '''
                        sam deploy \
                          --stack-name ${STACK_NAME} \
                          --region ${AWS_REGION} \
                          --capabilities CAPABILITY_IAM \
                          --no-confirm-changeset
                    '''
                }
            }
        }

        stage('Verify Deployment') {
            steps {
                sh '''
                    aws lambda list-functions \
                      --region ${AWS_REGION}
                '''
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
