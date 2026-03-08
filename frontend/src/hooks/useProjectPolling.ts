import { useEffect, useRef, useState } from 'react'
import { projectApi } from '../services/api'
import { Project, useProjectStore } from '../store/useProjectStore'

interface UseProjectPollingOptions {
  interval?: number // polling interval, default 10 seconds
  onProjectsUpdate?: (projects: Project[]) => void
  enabled?: boolean // whether polling is enabled
}

export const useProjectPolling = ({
  interval = 10000,
  onProjectsUpdate,
  enabled = true
}: UseProjectPollingOptions = {}) => {
  const [isPolling, setIsPolling] = useState(false)
  const intervalRef = useRef<number | null>(null)
  const [lastUpdateTime, setLastUpdateTime] = useState<number>(Date.now())
  const isDragging = useProjectStore(state => state.isDragging)

  const startPolling = () => {
    if (!enabled || intervalRef.current) return

    setIsPolling(true)

    const poll = async () => {
      try {
        // Read current isDragging state in real time
        const currentIsDragging = useProjectStore.getState().isDragging

        // Skip poll if drag is in progress
        if (currentIsDragging) {
          console.log('Skipping poll: dragging in progress')
          return
        }

        console.log('Polling projects...')
        const projects = await projectApi.getProjects()
        console.log('Polled projects:', projects)

        const hasProcessingProjects = projects.some(p => p.status === 'processing')

        if (onProjectsUpdate) {
          console.log('Calling onProjectsUpdate with:', projects)
          onProjectsUpdate(projects)
        }

        setLastUpdateTime(Date.now())

        // If no projects are processing, could reduce polling frequency dynamically
        if (!hasProcessingProjects) {
          // Dynamic polling rate adjustment logic can be implemented here
        }
      } catch (error) {
        console.error('Polling error:', error)
      }
    }

    // Execute immediately once
    poll()

    // Set interval timer
    intervalRef.current = setInterval(poll, interval)
  }

  const stopPolling = () => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current)
      intervalRef.current = null
    }
    setIsPolling(false)
  }

  const refreshNow = async () => {
    try {
      const projects = await projectApi.getProjects()
      if (onProjectsUpdate) {
        onProjectsUpdate(projects)
      }
      setLastUpdateTime(Date.now())
      return projects
    } catch (error) {
      console.error('Manual refresh error:', error)
      throw error
    }
  }

  useEffect(() => {
    if (enabled) {
      startPolling()
    } else {
      stopPolling()
    }

    return () => {
      stopPolling()
    }
  }, [enabled, interval])

  return {
    isPolling,
    lastUpdateTime,
    startPolling,
    stopPolling,
    refreshNow
  }
}

export default useProjectPolling
