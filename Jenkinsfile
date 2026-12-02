
pipeline {
    agent any

    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        IMAGE_NAME = 'python-api'
        CONTAINER_NAME = 'python-api'
        TEST_CONTAINER = "python-api-test-${BUILD_NUMBER}"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t $IMAGE_NAME:$BUILD_NUMBER .'
            }
        }

        stage('Run Tests') {
            steps {
                sh '''
                    rm -f test-results.xml

                    docker create \
                    --name $TEST_CONTAINER \
                    $IMAGE_NAME:$BUILD_NUMBER \
                    python -m pytest -v --junitxml=/app/test-results.xml

                    docker start -a $TEST_CONTAINER
                '''
            }

            post {
                always {
                    sh '''
                        docker cp $TEST_CONTAINER:/app/test-results.xml ./test-results.xml
                    '''

                    junit 'test-results.xml'
                }

                cleanup {
                    sh 'docker rm -f $TEST_CONTAINER || true'
                }
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    docker rm -f $CONTAINER_NAME || true

                    docker run -d \
                    --name $CONTAINER_NAME \
                    -p 127.0.0.1:5001:5001 \
                    --restart unless-stopped \
                    $IMAGE_NAME:$BUILD_NUMBER
                '''
            }
        }

        stage('Verify Deployment') {
            steps {
                retry(5) {
                    sleep 2
                    sh '''
                        docker exec $CONTAINER_NAME python -c "import urllib.request, json; response = urllib.request.urlopen('http://localhost:5001', timeout=5); assert response.status == 200; assert json.load(response) == {'status': 'success'}; print('Deployment successful')"
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'CI/CD pipeline completed successfully!'
        }

        failure {
            echo 'Pipeline failed. Check console output.'
        }
    }
}
