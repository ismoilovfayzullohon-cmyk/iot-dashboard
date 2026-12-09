pipeline {
    agent any
    stages {
        stage("Build Docker") {
            steps {
                sh "docker build -t iot-dashboard:latest ."
            }
        }
        stage("Test") {
            steps {
                sh "docker run --rm -e DISABLE_MQTT=1 iot-dashboard:latest pytest -v"
            }
        }
    }
}
