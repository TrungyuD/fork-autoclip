/**
 * Simplified progress system demo page
 */

import React, { useState } from 'react'
import {
  Card,
  Typography,
  Space,
  Button,
  Row,
  Col,
  Divider,
  message,
  Input,
  Select,
  Tag
} from 'antd'
import {
  PlayCircleOutlined,
  StopOutlined,
  ReloadOutlined,
  PlusOutlined
} from '@ant-design/icons'
import { SimpleProgressBar, BatchProgressBar } from '../components/SimpleProgressBar'
import { SimpleProjectCard } from '../components/SimpleProjectCard'
import { useSimpleProgressStore } from '../stores/useSimpleProgressStore'

const { Title, Text, Paragraph } = Typography
const { Option } = Select

// Mock project data
const mockProjects = [
  {
    id: 'demo-project-1',
    title: 'AI Technology Analysis Video',
    description: 'An in-depth analysis of the history of artificial intelligence development',
    status: 'pending',
    created_at: '2024-01-15T10:00:00Z',
    updated_at: '2024-01-15T10:00:00Z',
    category: 'knowledge'
  },
  {
    id: 'demo-project-2',
    title: 'Startup Experience Sharing',
    description: 'Sharing the highs and lows of the entrepreneurship journey',
    status: 'processing',
    created_at: '2024-01-14T15:30:00Z',
    updated_at: '2024-01-15T09:45:00Z',
    category: 'business'
  },
  {
    id: 'demo-project-3',
    title: 'Game Review Video',
    description: 'In-depth review of the latest games',
    status: 'completed',
    created_at: '2024-01-13T20:15:00Z',
    updated_at: '2024-01-14T16:20:00Z',
    category: 'entertainment'
  }
]

export const SimpleProgressDemo: React.FC = () => {
  const {
    startPolling,
    stopPolling,
    isPolling,
    getAllProgress,
    clearAllProgress
  } = useSimpleProgressStore()

  const [projects, setProjects] = useState(mockProjects)
  const [selectedProjectIds, setSelectedProjectIds] = useState<string[]>([])
  const [pollingInterval, setPollingInterval] = useState(2000)
  const [newProjectId, setNewProjectId] = useState('')

  // Simulate starting project processing
  const handleStartProcessing = (projectId: string) => {
    setProjects(prev => prev.map(p =>
      p.id === projectId ? { ...p, status: 'processing' } : p
    ))
    message.success(`Processing started for project: ${projectId}`)
  }

  // Simulate viewing details
  const handleViewDetails = (projectId: string) => {
    message.info(`View project details: ${projectId}`)
  }

  // Simulate deleting a project
  const handleDelete = (projectId: string) => {
    setProjects(prev => prev.filter(p => p.id !== projectId))
    message.success(`Project deleted: ${projectId}`)
  }

  // Simulate retrying a project
  const handleRetry = (projectId: string) => {
    setProjects(prev => prev.map(p =>
      p.id === projectId ? { ...p, status: 'processing' } : p
    ))
    message.success(`Retrying project: ${projectId}`)
  }

  // Add new project
  const handleAddProject = () => {
    if (!newProjectId.trim()) {
      message.warning('Please enter a project ID')
      return
    }

    const newProject = {
      id: newProjectId,
      title: `New Project ${newProjectId}`,
      description: 'This is a newly added demo project',
      status: 'pending' as const,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      category: 'default'
    }

    setProjects(prev => [...prev, newProject])
    setNewProjectId('')
    message.success(`Project added: ${newProjectId}`)
  }

  // Start polling selected projects
  const handleStartPolling = () => {
    if (selectedProjectIds.length === 0) {
      message.warning('Please select projects to poll')
      return
    }
    startPolling(selectedProjectIds, pollingInterval)
    message.success(`Started polling ${selectedProjectIds.length} project${selectedProjectIds.length !== 1 ? 's' : ''}`)
  }

  // Stop polling
  const handleStopPolling = () => {
    stopPolling()
    message.info('Polling stopped')
  }

  // Clear all progress
  const handleClearProgress = () => {
    clearAllProgress()
    message.success('All progress data cleared')
  }

  const allProgress = getAllProgress()

  return (
    <div style={{ padding: '24px', maxWidth: '1200px', margin: '0 auto' }}>
      <Title level={2}>Simplified Progress System Demo</Title>

      <Paragraph>
        This is a demo of a simplified progress system based on fixed stages and polling.
        The system uses 6 fixed stages with fixed weights, fetching the latest progress by polling the API.
      </Paragraph>

      <Divider />

      {/* Control panel */}
      <Card title="Control Panel" style={{ marginBottom: '24px' }}>
        <Space direction="vertical" style={{ width: '100%' }}>
          <Row gutter={16}>
            <Col span={8}>
              <Text strong>Polling Interval:</Text>
              <Select
                value={pollingInterval}
                onChange={setPollingInterval}
                style={{ width: '100%', marginTop: '8px' }}
              >
                <Option value={1000}>1 second</Option>
                <Option value={2000}>2 seconds</Option>
                <Option value={3000}>3 seconds</Option>
                <Option value={5000}>5 seconds</Option>
              </Select>
            </Col>
            <Col span={8}>
              <Text strong>Polling Status:</Text>
              <div style={{ marginTop: '8px' }}>
                <Tag color={isPolling ? 'green' : 'red'}>
                  {isPolling ? 'Polling active' : 'Not polling'}
                </Tag>
              </div>
            </Col>
            <Col span={8}>
              <Text strong>Progress Data:</Text>
              <div style={{ marginTop: '8px' }}>
                <Tag color="blue">
                  {Object.keys(allProgress).length} project{Object.keys(allProgress).length !== 1 ? 's' : ''}
                </Tag>
              </div>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={12}>
              <Space>
                <Button
                  type="primary"
                  icon={<PlayCircleOutlined />}
                  onClick={handleStartPolling}
                  disabled={isPolling}
                >
                  Start Polling
                </Button>
                <Button
                  icon={<StopOutlined />}
                  onClick={handleStopPolling}
                  disabled={!isPolling}
                >
                  Stop Polling
                </Button>
                <Button
                  icon={<ReloadOutlined />}
                  onClick={handleClearProgress}
                >
                  Clear Progress
                </Button>
              </Space>
            </Col>
            <Col span={12}>
              <Space>
                <Input
                  placeholder="Enter new project ID"
                  value={newProjectId}
                  onChange={(e) => setNewProjectId(e.target.value)}
                  onPressEnter={handleAddProject}
                />
                <Button
                  type="dashed"
                  icon={<PlusOutlined />}
                  onClick={handleAddProject}
                >
                  Add Project
                </Button>
              </Space>
            </Col>
          </Row>

          <Row>
            <Col span={24}>
              <Text strong>Select projects to poll:</Text>
              <div style={{ marginTop: '8px' }}>
                <Select
                  mode="multiple"
                  placeholder="Select projects"
                  value={selectedProjectIds}
                  onChange={setSelectedProjectIds}
                  style={{ width: '100%' }}
                >
                  {projects.map(project => (
                    <Option key={project.id} value={project.id}>
                      {project.title} ({project.status})
                    </Option>
                  ))}
                </Select>
              </div>
            </Col>
          </Row>
        </Space>
      </Card>

      {/* Batch progress display */}
      {selectedProjectIds.length > 0 && (
        <Card title="Batch Progress Display" style={{ marginBottom: '24px' }}>
          <BatchProgressBar
            projectIds={selectedProjectIds}
            autoStart={false}
            pollingInterval={pollingInterval}
            showDetails={true}
            onProgressUpdate={(projectId, progress) => {
              console.log(`Project ${projectId} progress update:`, progress)
            }}
          />
        </Card>
      )}

      {/* Project card list */}
      <Card title="Project List">
        <Row gutter={[16, 16]}>
          {projects.map(project => (
            <Col span={24} key={project.id}>
              <SimpleProjectCard
                project={project}
                onStartProcessing={handleStartProcessing}
                onViewDetails={handleViewDetails}
                onDelete={handleDelete}
                onRetry={handleRetry}
              />
            </Col>
          ))}
        </Row>
      </Card>

      {/* Current progress data */}
      {Object.keys(allProgress).length > 0 && (
        <Card title="Current Progress Data" style={{ marginTop: '24px' }}>
          <pre style={{
            background: '#f5f5f5',
            padding: '12px',
            borderRadius: '4px',
            fontSize: '12px',
            maxHeight: '300px',
            overflow: 'auto'
          }}>
            {JSON.stringify(allProgress, null, 2)}
          </pre>
        </Card>
      )}
    </div>
  )
}
