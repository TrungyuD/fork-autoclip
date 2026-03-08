import { useState } from 'react'
import { message } from 'antd'
import { projectApi } from '../services/api'

export const useCollectionVideoDownload = () => {
  const [isGenerating, setIsGenerating] = useState(false)

  const generateAndDownloadCollectionVideo = async (
    projectId: string,
    collectionId: string,
    collectionTitle: string
  ) => {
    if (isGenerating) return

    setIsGenerating(true)

    try {
      // Generate collection video in the user's current clip order
      message.info('Generating collection video in your specified order...')

      // Generate collection video (in user-adjusted order)
      await projectApi.generateCollectionVideo(projectId, collectionId)

      // Wait 1 second for backend to finish file generation, then download
      message.success('Collection video generated successfully, downloading...')

      setTimeout(async () => {
        try {
          await projectApi.downloadVideo(projectId, undefined, collectionId)
          message.success('Collection video download complete')
        } catch (downloadError) {
          console.error('Download failed:', downloadError)
          message.error('Download failed, please try again later')
        }
      }, 1000)

    } catch (error) {
      console.error('Failed to generate collection video:', error)
      message.error('Failed to generate collection video')
    } finally {
      setIsGenerating(false)
    }
  }

  return {
    isGenerating,
    generateAndDownloadCollectionVideo
  }
}
