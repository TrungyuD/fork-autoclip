/**
 * Progress system test page
 */

import React, { useState } from 'react'
import { Card, Button, Space, Typography, Row, Col, Input, Select, message } from 'antd'
import { PlayCircleOutlined, StopOutlined, ReloadOutlined } from '@ant-design/icons'
import { UnifiedStatusBar, SimpleProgressDisplay } from '../components/UnifiedStatusBar'
import { useSimpleProgressStore } from '../stores/useSimpleProgressStore'

const { Title, Text } = Typography
const { Option } = Select

export const ProgressTestPage: React.FC = () => {
  const { startPolling, stopPolling, isPolling, clearAllProgress } = useSimpleProgressStore()
  const [testProjectId, setTestProjectId] = useState('test-project-1')
  const [testStatus, setTestStatus] = useState('pending')
  const [downloadProgress, setDownloadProgress] = useState(0)

  // Simulate download start
  const handleStartDownload = () => {
    setTestStatus('downloading')
    setDownloadProgress(0)

    // Simulate download progress
    const interval = setInterval(() => {
      setDownloadProgress(prev => {
        if (prev >= 100) {
          clearInterval(interval)
          setTimeout(() => {
            setTestStatus('processing')
            message.success('Download complete, starting processing')
          }, 1000)
          return 100
        }
        return prev + Math.random() * 20
      })
    }, 500)
  }

  // Simulate processing start
  const handleStartProcessing = () => {
    setTestStatus('processing')
    startPolling([testProjectId], 2000)
    message.info('Processing started, check backend logs')
  }

  // Simulate completion
  const handleComplete = () => {
    setTestStatus('completed')
    stopPolling()
    message.success('Processing complete')
  }

  // Simulate failure
  const handleFail = () => {
    setTestStatus('failed')
    stopPolling()
    message.error('Processing failed')
  }

  // Reset
  const handleReset = () => {
    setTestStatus('pending')
    setDownloadProgress(0)
    stopPolling()
    clearAllProgress()
    message.info('Reset complete')
  }

  return (
    <div style={{ padding: '24px', maxWidth: '800px', margin: '0 auto' }}>
      <Title level={2}>Progress System Test</Title>

      <Card title="Test Control Panel" style={{ marginBottom: '24px' }}>
        <Space direction="vertical" style={{ width: '100%' }}>
          <Row gutter={16}>
            <Col span={12}>
              <Text strong>Project ID:</Text>
              <Input
                value={testProjectId}
                onChange={(e) => setTestProjectId(e.target.value)}
                placeholder="Enter project ID"
                style={{ marginTop: '8px' }}
              />
            </Col>
            <Col span={12}>
              <Text strong>Current Status:</Text>
              <Select
                value={testStatus}
                onChange={setTestStatus}
                style={{ width: '100%', marginTop: '8px' }}
              >
                <Option value="pending">Pending</Option>
                <Option value="downloading">Downloading</Option>
                <Option value="processing">Processing</Option>
                <Option value="completed">Completed</Option>
                <Option value="failed">Failed</Option>
              </Select>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={12}>
              <Text strong>Download Progress:</Text>
              <Input
                type="number"
                value={downloadProgress}
                onChange={(e) => setDownloadProgress(Number(e.target.value))}
                min={0}
                max={100}
                style={{ marginTop: '8px' }}
              />
            </Col>
            <Col span={12}>
              <Text strong>Polling Status:</Text>
              <div style={{ marginTop: '8px' }}>
                <Text type={isPolling ? 'success' : 'secondary'}>
                  {isPolling ? 'Polling active' : 'Not polling'}
                </Text>
              </div>
            </Col>
          </Row>

          <Space wrap>
            <Button
              type="primary"
              icon={<PlayCircleOutlined />}
              onClick={handleStartDownload}
              disabled={testStatus !== 'pending'}
            >
              Start Download
            </Button>
            <Button
              icon={<PlayCircleOutlined />}
              onClick={handleStartProcessing}
              disabled={testStatus !== 'downloading' && testStatus !== 'pending'}
            >
              Start Processing
            </Button>
            <Button
              type="primary"
              onClick={handleComplete}
              disabled={testStatus !== 'processing'}
            >
              Complete
            </Button>
            <Button
              danger
              onClick={handleFail}
              disabled={testStatus !== 'processing'}
            >
              Fail
            </Button>
            <Button
              icon={<ReloadOutlined />}
              onClick={handleReset}
            >
              Reset
            </Button>
          </Space>
        </Space>
      </Card>

      <Card title="Status Display Test">
        <Space direction="vertical" style={{ width: '100%' }}>
          <Text strong>Unified Status Bar:</Text>
          <UnifiedStatusBar
            projectId={testProjectId}
            status={testStatus}
            downloadProgress={downloadProgress}
            onStatusChange={(newStatus) => {
              console.log('Status changed:', newStatus)
            }}
            onDownloadProgressUpdate={(progress) => {
              console.log('Download progress update:', progress)
            }}
          />

          <Text strong>Detailed Progress Display:</Text>
          <SimpleProgressDisplay
            projectId={testProjectId}
            status={testStatus}
            showDetails={true}
          />

          <Text strong>Instructions:</Text>
          <ul style={{ fontSize: '12px', color: '#666' }}>
            <li>Click "Start Download" to simulate the download process; progress will increase automatically</li>
            <li>After download completes, status will automatically switch to "Processing"</li>
            <li>While processing, the backend API is polled for progress</li>
            <li>You can manually click "Complete" or "Fail" to test terminal states</li>
            <li>Click "Reset" to clear all state</li>
          </ul>
        </Space>
      </Card>
    </div>
  )
}
