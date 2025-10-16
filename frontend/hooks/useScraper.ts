'use client'

import { useState, useCallback, useEffect, useRef } from 'react'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000'

interface ScrapeData {
  url: string
  keywords: string[]
  dataFormat: string
  maxDepth: number
}

interface JobStatus {
  job_id: string
  status: string
  progress: number
  stage: string
  data?: any
  error?: string
}

export function useScraper() {
  const [jobId, setJobId] = useState<string | null>(null)
  const [status, setStatus] = useState<string>('idle')
  const [progress, setProgress] = useState<number>(0)
  const [stage, setStage] = useState<string>('idle')
  const [data, setData] = useState<any>(null)
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState<boolean>(false)
  
  const eventSourceRef = useRef<EventSource | null>(null)

  const startScrape = useCallback(async (scrapeData: ScrapeData) => {
    try {
      setIsLoading(true)
      setError(null)
      setData(null)
      
      const response = await axios.post(`${API_URL}/api/scrape`, {
        url: scrapeData.url,
        keywords: scrapeData.keywords,
        data_format: scrapeData.dataFormat,
        max_depth: scrapeData.maxDepth
      })

      const newJobId = response.data.job_id
      setJobId(newJobId)
      setStatus('pending')
      setProgress(0)
      setStage('initializing')
      
      // Start SSE streaming for real-time updates
      startSSE(newJobId)
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Failed to start scraping')
      setIsLoading(false)
    }
  }, [])

  const startSSE = useCallback((jobId: string) => {
    // Close existing connection if any
    if (eventSourceRef.current) {
      eventSourceRef.current.close()
    }

    // Create new EventSource for SSE
    const eventSource = new EventSource(`${API_URL}/api/scrape/${jobId}/stream`)
    eventSourceRef.current = eventSource

    eventSource.onmessage = (event) => {
      try {
        const update = JSON.parse(event.data)
        
        // Check if stream is done
        if (update.status === 'done') {
          eventSource.close()
          eventSourceRef.current = null
          setIsLoading(false)
          return
        }

        // Update state with new progress
        if (update.job_id) {
          setStatus(update.status)
          setProgress(update.progress)
          setStage(update.stage)

          if (update.data) {
            setData(update.data)
          }

          if (update.error) {
            setError(update.error)
          }

          // Stop loading if job is completed or failed
          if (update.status === 'completed' || update.status === 'failed') {
            eventSource.close()
            eventSourceRef.current = null
            setIsLoading(false)
          }
        }
      } catch (err) {
        // Error parsing SSE message - handled gracefully
      }
    }

    eventSource.onerror = (err) => {
      // SSE connection error - handled gracefully
      eventSource.close()
      eventSourceRef.current = null
      
      // Fallback to single status check
      fetchFinalStatus(jobId)
    }
  }, [])

  const fetchFinalStatus = useCallback(async (jobId: string) => {
    try {
      const response = await axios.get<JobStatus>(`${API_URL}/api/scrape/${jobId}`)
      const jobStatus = response.data

      setStatus(jobStatus.status)
      setProgress(jobStatus.progress)
      setStage(jobStatus.stage)
      
      if (jobStatus.data) {
        setData(jobStatus.data)
      }
      
      if (jobStatus.error) {
        setError(jobStatus.error)
      }
      
      setIsLoading(false)
    } catch (err) {
      // Error fetching final status - handled gracefully
      setIsLoading(false)
    }
  }, [])

  // Cleanup SSE connection on unmount
  useEffect(() => {
    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close()
      }
    }
  }, [])

  return {
    jobId,
    status,
    progress,
    stage,
    data,
    error,
    startScrape,
    isLoading
  }
}

