
pipeline {
    agent any

    parameters {
        // 浏览器类型选择
        choice(
            name: 'BROWSER',
            choices: ['chromium', 'firefox', 'webkit'],
            description: '选择要运行测试的浏览器类型'
        )

        // 是否使用无头模式
        booleanParam(
            name: 'HEADLESS',
            defaultValue: true,
            description: '是否使用无头模式运行浏览器'
        )

        // 测试环境选择
        choice(
            name: 'ENV',
            choices: ['test', 'staging', 'prod'],
            description: '选择测试环境'
        )

        // 测试标记选择
        choice(
            name: 'MARKER',
            choices: ['all', 'smoke', 'regression'],
            description: '选择要运行的测试标记'
        )

        // 并行进程数
        string(
            name: 'WORKERS',
            defaultValue: '3',
            description: '并行执行的进程数（建议不超过CPU核心数）'
        )
    }

    stages {
        stage('Checkout') {
            steps {
                echo '拉取代码...'
                checkout scm
            }
        }

        stage('Setup Environment') {
            steps {
                echo '设置Python环境...'

                // 安装依赖
                sh '''
                    pip install --upgrade pip
                    pip install -r requirements.txt
                    playwright install
                '''
            }
        }

        stage('Run Tests') {
            steps {
                echo '开始运行测试...'

                script {
                    // 构建pytest命令
                    def pytestCmd = 'python -m pytest'

                    // 添加浏览器参数
                    pytestCmd += " --browser-type=${params.BROWSER}"

                    // 添加无头模式参数
                    pytestCmd += " --headless=${params.HEADLESS}"

                    // 添加环境参数
                    pytestCmd += " --env=${params.ENV}"

                    // 添加测试标记
                    if (params.MARKER != 'all') {
                        pytestCmd += " -m ${params.MARKER}"
                    }

                    // 添加并行执行参数
                    pytestCmd += " -n ${params.WORKERS}"

                    // 执行测试
                    sh pytestCmd
                }
            }
            post {
                always {
                    echo '测试执行完成，收集结果...'
                }
            }
        }

        stage('Generate Allure Report') {
            steps {
                echo '生成Allure报告...'

                // 生成Allure报告
                sh '''
                    allure generate reports/allure-results -o reports/allure-report --clean
                '''
            }
        }
    }

    post {
        always {
            echo '清理工作空间...'

            // 发布Allure报告
            allure includeProperties: false,
                  jdk: '',
                  results: [[path: 'reports/allure-results']]

            // 归档日志文件
            archiveArtifacts artifacts: 'logs/**', allowEmptyArchive: true

            // 归档测试报告
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
        }

        success {
            echo '测试执行成功！'
        }

        failure {
            echo '测试执行失败！'
        }
    }
}
