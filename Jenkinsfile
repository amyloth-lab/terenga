pipeline {
    agent any

    options {
        buildDiscarder(logRotator(numToKeepStr: '15'))
        timestamps()
        timeout(time: 15, unit: 'MINUTES')
        disableConcurrentBuilds()
    }
    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        REGISTRY      = 'ghcr.io'
        IMAGE_NAME    = 'ghcr.io/amyloth-lab/terenga'
        GITOPS_REPO   = 'git@github.com:amyloth-lab/homelab-gitops.git'
        SMOKE_NAME    = "terenga-smoke-${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout & Metadata') {
            steps {
                checkout scm
                script {
                    env.GIT_SHA = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    env.GIT_BRANCH_NAME = sh(script: 'git rev-parse --abbrev-ref HEAD', returnStdout: true).trim()
                }
                echo "Building ${IMAGE_NAME}:${env.GIT_SHA} from branch ${env.GIT_BRANCH_NAME}"
            }
        }

        stage('Build OCI Image (Podman 5)') {
            steps {
                sh """
                    podman build \
                      --build-arg GIT_SHA=${env.GIT_SHA} \
                      --build-arg APP_VERSION=0.1.${env.BUILD_NUMBER} \
                      -t ${IMAGE_NAME}:${env.GIT_SHA} \
                      -f Containerfile .
                """
            }
        }

        stage('Run Unit Tests in Container') {
            steps {
                sh """
                    podman run --rm ${IMAGE_NAME}:${env.GIT_SHA} pytest -v
                """
            }
        }

        stage('Smoke Test Container (Rootless Pasta)') {
            steps {
                sh """
                    podman run -d --name ${SMOKE_NAME} -p 18080:8080 ${IMAGE_NAME}:${env.GIT_SHA}
                    for i in \$(seq 1 10); do
                        if curl -sf http://127.0.0.1:18080/healthz >/dev/null; then
                            break
                        fi
                        sleep 1
                    done
                    curl -sf http://127.0.0.1:18080/healthz
                    curl -sf http://127.0.0.1:18080/readyz
                    curl -sf http://127.0.0.1:18080/
                """
            }
        }

        stage('Push Image to GHCR') {
            when {
                branch 'main'
            }
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'ghcr-credentials',
                    usernameVariable: 'GHCR_USER',
                    passwordVariable: 'GHCR_TOKEN'
                )]) {
                    sh """
                        echo "\${GHCR_TOKEN}" | podman login ${REGISTRY} -u "\${GHCR_USER}" --password-stdin
                        podman tag ${IMAGE_NAME}:${env.GIT_SHA} ${IMAGE_NAME}:latest
                        podman push ${IMAGE_NAME}:${env.GIT_SHA}
                        podman push ${IMAGE_NAME}:latest
                        podman logout ${REGISTRY}
                    """
                }
            }
        }

        stage('Promote Image Tag to GitOps (dev)') {
            when {
                branch 'main'
            }
            steps {
                sshagent(credentials: ['gitops-repo-ssh-key']) {
                    sh """
                        rm -rf homelab-gitops
                        git clone --depth 1 ${GITOPS_REPO} homelab-gitops
                        cd homelab-gitops

                        if [ ! -f apps/terenga/overlays/dev/kustomization.yaml ]; then
                            echo "WARNING: apps/terenga/overlays/dev/kustomization.yaml not created yet (scheduled for Day 8). Skipping GitOps commit."
                            exit 0
                        fi

                        sed -i 's|newTag:.*|newTag: "${env.GIT_SHA}"|' apps/terenga/overlays/dev/kustomization.yaml
                        git add apps/terenga/overlays/dev/kustomization.yaml

                        if git diff --cached --quiet; then
                            echo "No tag change detected."
                        else
                            git commit -m "ci(terenga): deploy ${env.GIT_SHA} to dev [skip ci]"
                            git push origin main
                        fi
                    """
                }
            }
        }
    }

    post {
        always {
            sh """
                podman rm -f ${SMOKE_NAME} 2>/dev/null || true
                podman image prune -f 2>/dev/null || true
            """
        }
    }
}
