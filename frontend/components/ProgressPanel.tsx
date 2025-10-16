'use client'

import { CheckCircle, XCircle, Loader2, AlertCircle } from 'lucide-react'

interface ProgressPanelProps {
  status: string
  progress: number
  stage: string
  error?: string | null
}

const stages = [
  { id: 'initializing', label: 'Initializing' },
  { id: 'discovery', label: 'Discovering Structure' },
  { id: 'ai_analysis', label: 'AI Analysis' },
  { id: 'execution', label: 'Extracting Data' },
  { id: 'aggregation', label: 'Aggregating Results' },
  { id: 'complete', label: 'Complete' }
]

export default function ProgressPanel({ status, progress, stage, error }: ProgressPanelProps) {
  const getStatusIcon = () => {
    if (status === 'failed') {
      return <XCircle className="w-6 h-6 text-red-600" />
    }
    if (status === 'completed') {
      return <CheckCircle className="w-6 h-6 text-green-600" />
    }
    return <Loader2 className="w-6 h-6 text-primary-600 animate-spin" />
  }

  const getStatusColor = () => {
    if (status === 'failed') return 'text-red-600'
    if (status === 'completed') return 'text-green-600'
    return 'text-primary-600'
  }

  const getStageStatus = (stageId: string) => {
    const currentIndex = stages.findIndex(s => s.id === stage)
    const stageIndex = stages.findIndex(s => s.id === stageId)
    
    if (stageIndex < currentIndex) return 'completed'
    if (stageIndex === currentIndex) return 'active'
    return 'pending'
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          {getStatusIcon()}
          <div>
            <h3 className={`text-subtitle ${getStatusColor()}`}>
              {status === 'pending' && 'Pending'}
              {status === 'running' && 'Processing'}
              {status === 'completed' && 'Completed'}
              {status === 'failed' && 'Failed'}
            </h3>
            <p className="text-caption capitalize">
              {stage.replace('_', ' ')}
            </p>
          </div>
        </div>
        <div className="text-right">
          <div className="text-title">{progress}%</div>
          <div className="text-small">Progress</div>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="progress-bar mb-6">
        <div
          className="progress-fill"
          style={{ width: `${progress}%` }}
        />
      </div>

      {/* Stage Timeline */}
      <div className="space-y-3">
        {stages.map((s, index) => {
          const stageStatus = getStageStatus(s.id)
          return (
            <div key={s.id} className="flex items-center gap-3">
              <div className="flex-shrink-0">
                {stageStatus === 'completed' ? (
                  <CheckCircle className="w-5 h-5" style={{ color: 'var(--color-success)' }} />
                ) : stageStatus === 'active' ? (
                  <Loader2 className="w-5 h-5 animate-spin" style={{ color: 'var(--color-accent)' }} />
                ) : (
                  <div className="w-5 h-5 rounded-full border-2" style={{ borderColor: 'var(--color-border)' }} />
                )}
              </div>
              <div className="flex-1">
                <div className={`text-caption font-medium ${
                  stageStatus === 'completed' ? 'text-green-600' :
                  stageStatus === 'active' ? 'text-blue-600' :
                  'text-gray-400'
                }`}>
                  {s.label}
                </div>
              </div>
            </div>
          )
        })}
      </div>

      {/* Error Message */}
      {error && (
        <div className="mt-6 p-4 rounded-lg flex items-start gap-3" style={{ 
          backgroundColor: '#fef2f2', 
          border: '1px solid #fecaca' 
        }}>
          <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5" style={{ color: 'var(--color-error)' }} />
          <div>
            <h4 className="text-caption font-semibold mb-1" style={{ color: '#991b1b' }}>Error</h4>
            <p className="text-caption" style={{ color: '#b91c1c' }}>{error}</p>
          </div>
        </div>
      )}
    </div>
  )
}

