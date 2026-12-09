pipeline {
    agent any
    environment {
        DISABLE_MQTT = "1"
    }
    stages {
        stage("Test") {
            steps {
                sh "pytest -v"
            }
        }
        stage("Build Docker") {
            steps {
                sh "docker build -t iot-dashboard:latest ."
            }
        }
    }
}
