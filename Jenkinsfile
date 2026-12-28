pipeline {
    agent { label 'python' }

    options {
        skipDefaultCheckout(true)
        timeout(time: 15, unit: 'MINUTES')
    }

    stages {
        stage('Recuperer le projet') {
            steps {
                checkout scm
                sh 'git log -1 --format="Commit recupere : %h"'
            }
        }

        stage('Tests Python') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install -r requirements-dev.txt
                    .venv/bin/python -m pytest -W error
                '''
            }
        }
    }
}
