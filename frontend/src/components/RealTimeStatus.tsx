import React, { useEffect, useState, useCallback } from 'react';
import { Card, Row, Col, Statistic, Space, Tag, Button, Typography } from 'antd';
import {
  WifiOutlined,
  WifiOutlined as WifiDisconnectedOutlined,
  SyncOutlined,
  ExclamationCircleOutlined,
  ReloadOutlined
} from '@ant-design/icons';
import { TaskProgress } from './TaskProgress';
import { NotificationList } from './NotificationList';
// import { useWebSocket, WebSocketEventMessage } from '../hooks/useWebSocket'  // WebSocket system disabled
import { useNotifications } from '../hooks/useNotifications';
import { useProjectStore } from '../store/useProjectStore';
import { projectApi } from '../api/projectApi';

const { Text } = Typography;

interface RealTimeStatusProps {
  userId: string;
}

export const RealTimeStatus: React.FC<RealTimeStatusProps> = ({ userId }) => {
  console.log('RealTimeStatus component loaded');
  const { setProjects } = useProjectStore();

  const [tasks, setTasks] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  // Use simple status management directly, avoid complex hooks
  const loadProjectTasks = useCallback(async (projectId: string) => {
    console.log('Loading project tasks:', projectId);
    setLoading(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/tasks/project/${projectId}`);
      console.log('API response status:', response.status);

      if (response.ok) {
        const data = await response.json();
        const projectTasks = data.items || []; // Use correct field name
        console.log('Tasks fetched:', projectTasks.length);

        // Convert to format expected by TaskProgress component
        const formattedTasks = projectTasks.map((task: any) => ({
          id: task.id,
          status: task.status,
          progress: task.progress || 0,
          message: task.name || `Task ${task.id}`, // Use name field or default value
          updatedAt: task.created_at || task.updated_at || new Date().toISOString(),
          project_id: task.project_id // Add project ID field
        }));

        setTasks(formattedTasks);
      } else {
        console.error('API call failed:', response.status, response.statusText);
      }
    } catch (error) {
      console.error('Failed to load project tasks:', error);
    } finally {
      setLoading(false);
      console.log('Task loading complete');
    }
  }, []);

  const {
    notifications,
    unreadCount,
    markAsRead,
    removeNotification,
    markAllAsRead,
    clearAll: clearAllNotifications,
    handleSystemNotification,
    handleErrorNotification
  } = useNotifications();

  // WebSocket functionality disabled, using new simplified progress system
  // const handleWebSocketMessage = async (message: WebSocketEventMessage) => {
  //   console.log('Received WebSocket message:', message);
  //
  //   switch (message.type) {
  //     case 'task_update':
  //       console.log('Received task update:', message);
  //       // Process task update, updating project status
  //       if (message.task_id && message.status) {
  //         console.log('Task status update:', message.task_id, message.status);
  //         // Refresh project list with latest status
  //         try {
  //           const projects = await projectApi.getProjects();
  //           setProjects(projects);
  //           console.log('Project list refreshed');
  //         } catch (error) {
  //           console.error('Failed to refresh project list:', error);
  //         }
  //       }
  //       break;
  //
  //     case 'project_update':
  //       console.log('Received project update:', message);
  //       // Process project update
  //       if (message.project_id && message.status) {
  //         console.log('Project status update:', message.project_id, message.status);
  //         // Refresh project list with latest status
  //         try {
  //           const projects = await projectApi.getProjects();
  //           setProjects(projects);
  //           console.log('Project list refreshed');
  //         } catch (error) {
  //           console.error('Failed to refresh project list:', error);
  //         }
  //       }
  //       break;
  //
  //     case 'system_notification':
  //       // Only process important system notifications
  //       if (message.level === 'success' || message.level === 'error') {
  //         handleSystemNotification(message);
  //       }
  //       break;
  //
  //     case 'error_notification':
  //       handleErrorNotification(message);
  //       break;
  //
  //     case 'task_progress_update':
  //       console.log('Received task progress update:', message);
  //       // Process task progress update
  //       if (message.project_id && message.progress !== undefined) {
  //         console.log('Task progress update:', message.project_id, message.progress + '%', message.step_name);
  //         // Here we can update project status or trigger other UI updates
  //       }
  //       break;
  //
  //     default:
  //       console.log('Ignoring unknown WebSocket message type:', (message as any).type);
  //   }
  // };

  // const {
  //   isConnected,
  //   connectionStatus,
  //   connect,
  //   disconnect,
  //   subscribeToTopic,
  //   unsubscribeFromTopic,
  //   sendMessage
  // } = useWebSocket({
  //   userId,
  //   onMessage: handleWebSocketMessage
  // });

  // Load project tasks
  useEffect(() => {
    // Pass a specific project ID here, or get it from props
    const projectId = '64d5768e-7b6b-40d0-9aed-f216768a6526'; // Example project ID
    console.log('Loading project tasks:', projectId);
    loadProjectTasks(projectId);
  }, []); // Remove loadProjectTasks dependency to avoid infinite loop

  // WebSocket status functions disabled
  // const getConnectionStatusColor = () => {
  //   switch (connectionStatus) {
  //     case 'connected': return 'success';
  //     case 'connecting': return 'processing';
  //     case 'disconnected': return 'default';
  //     case 'error': return 'error';
  //     default: return 'default';
  //   }
  // };

  // const getConnectionStatusText = () => {
  //   switch (connectionStatus) {
  //     case 'connected': return 'Connected';
  //     case 'connecting': return 'Connecting';
  //     case 'disconnected': return 'Disconnected';
  //     case 'error': return 'Connection Error';
  //     default: return 'Unknown';
  //   }
  // };

  // const getConnectionIcon = () => {
  //   switch (connectionStatus) {
  //     case 'connected': return <WifiOutlined />;
  //     case 'connecting': return <SyncOutlined spin />;
  //     case 'disconnected': return <WifiDisconnectedOutlined />;
  //     case 'error': return <ExclamationCircleOutlined />;
  //     default: return <WifiDisconnectedOutlined />;
  //   }
  // };

  return (
    <div style={{ padding: 16 }}>
      <Row gutter={[16, 16]}>
        {/* WebSocket connection status disabled */}
        {/* <Col span={24}>
          <Card size="small">
            <Space>
              {getConnectionIcon()}
              <Text>WebSocket Status: </Text>
              <Tag color={getConnectionStatusColor()}>
                {getConnectionStatusText()}
              </Tag>
              <Button
                size="small"
                icon={<ReloadOutlined />}
                onClick={isConnected ? disconnect : connect}
              >
                {isConnected ? 'Disconnect' : 'Connect'}
              </Button>
            </Space>
          </Card>
        </Col> */}

        {/* Statistics */}
        <Col span={6}>
          <Card size="small">
            <Statistic
              title="Total Tasks"
              value={tasks.length}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card size="small">
            <Statistic
              title="Load Status"
              value={loading ? 'Loading' : 'Complete'}
              valueStyle={{ color: loading ? '#52c41a' : '#999' }}
            />
          </Card>
        </Col>
        {/* WebSocket connection status disabled */}
        {/* <Col span={6}>
          <Card size="small">
            <Statistic
              title="Connection Status"
              value={isConnected ? 'Connected' : 'Disconnected'}
              valueStyle={{ color: isConnected ? '#722ed1' : '#ff4d4f' }}
            />
          </Card>
        </Col> */}
        <Col span={6}>
          <Card size="small">
            <Statistic
              title="Unread Notifications"
              value={unreadCount}
              valueStyle={{ color: unreadCount > 0 ? '#ff4d4f' : '#999' }}
            />
          </Card>
        </Col>

        {/* Task Progress */}
        <Col span={12}>
          <Card
            title="Task Progress"
            size="small"
            extra={
              <Button size="small" onClick={() => setTasks([])}>
                Clear
              </Button>
            }
          >
            <div style={{ maxHeight: 300, overflowY: 'auto' }}>
              {tasks.length === 0 ? (
                <div style={{ textAlign: 'center', padding: 20, color: '#999' }}>
                  No Tasks
                </div>
              ) : (
                tasks.map((task) => (
                  <TaskProgress
                    key={task.id}
                    task={task}
                    projectId={task.project_id || userId} // Use task's project ID, fall back to userId
                  />
                ))
              )}
            </div>
          </Card>
        </Col>

        {/* Notification List */}
        <Col span={12}>
          <NotificationList
            notifications={notifications}
            unreadCount={unreadCount}
            onMarkAsRead={markAsRead}
            onRemove={removeNotification}
            onMarkAllAsRead={markAllAsRead}
            onClearAll={clearAllNotifications}
            maxHeight={300}
          />
        </Col>
      </Row>
    </div>
  );
};
