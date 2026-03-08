import React from 'react'
import { Layout, Card, Form, Input, Button, Typography, Space, Alert, Divider, Row, Col } from 'antd'
import { KeyOutlined, SaveOutlined, ApiOutlined, SettingOutlined, InfoCircleOutlined } from '@ant-design/icons'
import './SettingsPage.css'

const { Content } = Layout
const { Title, Text, Paragraph } = Typography

const SettingsPageTest: React.FC = () => {
  const [form] = Form.useForm()

  return (
    <Content className="settings-page">
      <div className="settings-container">
        <Title level={2} className="settings-title">
          <SettingOutlined /> System Configuration Test
        </Title>

        <Card title="API Configuration" className="settings-card">
          <Alert
            message="Configuration Guide"
            description="Please configure the Tongyi Qianwen API key to enable AI auto-clip functionality. You can obtain an API key from the Alibaba Cloud Console."
            type="info"
            showIcon
            className="settings-alert"
          />

          <Form
            form={form}
            layout="vertical"
            className="settings-form"
            initialValues={{
              model_name: 'qwen-plus',
              chunk_size: 5000,
              min_score_threshold: 0.7,
              max_clips_per_collection: 5
            }}
          >
            <Form.Item
              label="DashScope API Key"
              name="dashscope_api_key"
              className="form-item"
              rules={[
                { required: true, message: 'Please enter an API key' },
                { min: 10, message: 'API key must be at least 10 characters' }
              ]}
            >
              <Input.Password
                placeholder="Please enter your Tongyi Qianwen API key"
                prefix={<KeyOutlined />}
                className="settings-input"
              />
            </Form.Item>

            <Form.Item className="form-item">
              <Button
                type="default"
                icon={<ApiOutlined />}
                className="test-button"
              >
                Test Connection
              </Button>
            </Form.Item>

            <Divider className="settings-divider" />

            <Title level={4} className="section-title">Model Configuration</Title>

            <Row gutter={16}>
              <Col span={12}>
                <Form.Item
                  label="Model Name"
                  name="model_name"
                  className="form-item"
                >
                  <Input placeholder="qwen-plus" className="settings-input" />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item
                  label="Text Chunk Size"
                  name="chunk_size"
                  className="form-item"
                >
                  <Input
                    type="number"
                    placeholder="5000"
                    addonAfter="chars"
                    className="settings-input"
                  />
                </Form.Item>
              </Col>
            </Row>

            <Row gutter={16}>
              <Col span={12}>
                <Form.Item
                  label="Minimum Score Threshold"
                  name="min_score_threshold"
                  className="form-item"
                >
                  <Input
                    type="number"
                    step="0.1"
                    min="0"
                    max="1"
                    placeholder="0.7"
                    className="settings-input"
                  />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item
                  label="Max Clips per Collection"
                  name="max_clips_per_collection"
                  className="form-item"
                >
                  <Input
                    type="number"
                    placeholder="5"
                    addonAfter="clips"
                    className="settings-input"
                  />
                </Form.Item>
              </Col>
            </Row>

            <Form.Item className="form-item">
              <Button
                type="primary"
                htmlType="submit"
                icon={<SaveOutlined />}
                size="large"
                className="save-button"
              >
                Save Settings
              </Button>
            </Form.Item>
          </Form>
        </Card>

        <Card title="Usage Guide" className="settings-card">
          <Space direction="vertical" size="large" className="instructions-space">
            <div className="instruction-item">
              <Title level={5} className="instruction-title">
                <InfoCircleOutlined /> 1. Obtain an API Key
              </Title>
              <Paragraph className="instruction-text">
                Visit the Alibaba Cloud Console &rarr; Artificial Intelligence &rarr; Tongyi Qianwen &rarr; API Key Management, and create a new API key.
              </Paragraph>
            </div>

            <div className="instruction-item">
              <Title level={5} className="instruction-title">
                <InfoCircleOutlined /> 2. Configuration Parameter Descriptions
              </Title>
              <Paragraph className="instruction-text">
                &bull; <Text strong>Text Chunk Size</Text>: Affects processing speed and accuracy; 5000 chars recommended<br />
                &bull; <Text strong>Score Threshold</Text>: Only segments scoring above this value will be kept<br />
                &bull; <Text strong>Clips per Collection</Text>: Controls the number of clips in each topic collection
              </Paragraph>
            </div>

            <div className="instruction-item">
              <Title level={5} className="instruction-title">
                <InfoCircleOutlined /> 3. Test Connection
              </Title>
              <Paragraph className="instruction-text">
                It is recommended to test the API key before saving to ensure the service is running correctly.
              </Paragraph>
            </div>
          </Space>
        </Card>
      </div>
    </Content>
  )
}

export default SettingsPageTest
