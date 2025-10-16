'use client'

import { useState, useMemo } from 'react'
import { Download, Copy, Check, Search, Wand2, Loader2 } from 'lucide-react'
import CleanDataModal from './CleanDataModal'

interface DataTableProps {
  data: any
}

export default function DataTable({ data }: DataTableProps) {
  const [copied, setCopied] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')
  const [sortColumn, setSortColumn] = useState<string | null>(null)
  const [sortDirection, setSortDirection] = useState<'asc' | 'desc'>('asc')
  const [cleaningCells, setCleaningCells] = useState<Set<string>>(new Set())
  const [cleanedData, setCleanedData] = useState<{[key: string]: string}>({})
  const [modalOpen, setModalOpen] = useState(false)
  const [modalData, setModalData] = useState<{
    originalText: string
    cleanedText: string
    column: string
  } | null>(null)

  const handleCopy = () => {
    const jsonString = JSON.stringify(data, null, 2)
    navigator.clipboard.writeText(jsonString)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const handleDownload = () => {
    const jsonString = JSON.stringify(data, null, 2)
    const blob = new Blob([jsonString], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `scraped-data-${Date.now()}.json`
    a.style.visibility = 'hidden'
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  const handleCopyCell = (value: any) => {
    const textToCopy = typeof value === 'object' ? JSON.stringify(value, null, 2) : String(value || '')
    navigator.clipboard.writeText(textToCopy)
    // You could add a toast notification here
  }

  const handleCleanCell = async (rowIndex: number, columnKey: string, value: any) => {
    const cellKey = `${rowIndex}-${columnKey}`
    setCleaningCells(prev => new Set(prev).add(cellKey))
    
    try {
      const response = await fetch('/api/clean-cell', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          text: String(value || ''),
          column: columnKey
        })
      })
      
      if (response.ok) {
        const cleaned = await response.json()
        setCleanedData(prev => ({
          ...prev,
          [cellKey]: cleaned.cleaned_text
        }))
        
        // Show modal with cleaned data
        setModalData({
          originalText: String(value || ''),
          cleanedText: cleaned.cleaned_text,
          column: columnKey
        })
        setModalOpen(true)
      }
    } catch (error) {
      // Error cleaning cell - handled gracefully
    } finally {
      setCleaningCells(prev => {
        const newSet = new Set(prev)
        newSet.delete(cellKey)
        return newSet
      })
    }
  }

  const getCellValue = (rowIndex: number, columnKey: string, originalValue: any) => {
    const cellKey = `${rowIndex}-${columnKey}`
    return cleanedData[cellKey] || originalValue
  }

  // Filter and sort data
  const processedData = useMemo(() => {
    if (!data || !data.data) return null
    
    const actualData = data.data
    
    // Handle records array (from pandas aggregator)
    if (actualData.records && Array.isArray(actualData.records)) {
      let filtered = actualData.records
      
      // Apply search filter
      if (searchTerm) {
        filtered = filtered.filter((record: any) =>
          Object.values(record).some(val =>
            String(val).toLowerCase().includes(searchTerm.toLowerCase())
          )
        )
      }
      
      // Apply sorting
      if (sortColumn) {
        filtered = [...filtered].sort((a: any, b: any) => {
          const aVal = a[sortColumn]
          const bVal = b[sortColumn]
          
          if (aVal === bVal) return 0
          
          const comparison = aVal < bVal ? -1 : 1
          return sortDirection === 'asc' ? comparison : -comparison
        })
      }
      
      return { ...actualData, records: filtered }
    }
    
    return actualData
  }, [data, searchTerm, sortColumn, sortDirection])

  const handleSort = (column: string) => {
    if (sortColumn === column) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc')
    } else {
      setSortColumn(column)
      setSortDirection('asc')
    }
  }

  const renderData = () => {
    if (!data || !data.data) {
      return <div className="text-gray-500">No data available</div>
    }

    const actualData = processedData || data.data

    // Handle different data formats
    if (data.format === 'csv' && typeof actualData === 'string') {
      return (
        <div className="overflow-x-auto">
          <pre className="text-sm text-gray-800 whitespace-pre-wrap break-words">
            {actualData}
          </pre>
        </div>
      )
    }

    // Handle table format (array of objects)
    if (Array.isArray(actualData) && actualData.length > 0) {
      const keys = Object.keys(actualData[0])
      return (
        <div className="overflow-x-auto">
          <table className="min-w-full" style={{ borderCollapse: 'separate', borderSpacing: '0' }}>
            <thead>
              <tr style={{ backgroundColor: 'var(--color-border)' }}>
                {keys.map((key) => (
                  <th
                    key={key}
                    className="px-6 py-3 text-left cursor-pointer transition-colors duration-200"
                    style={{
                      fontSize: 'var(--font-size-xs)',
                      fontWeight: '500',
                      color: 'var(--color-text-secondary)',
                      textTransform: 'uppercase',
                      letterSpacing: '0.05em'
                    }}
                    onClick={() => handleSort(key)}
                    onMouseEnter={(e) => {
                      e.currentTarget.style.backgroundColor = 'var(--color-text-tertiary)'
                    }}
                    onMouseLeave={(e) => {
                      e.currentTarget.style.backgroundColor = 'var(--color-border)'
                    }}
                  >
                    <div className="flex items-center gap-1">
                      <span>{key}</span>
                      {sortColumn === key && (
                        <span style={{ color: 'var(--color-accent)' }}>
                          {sortDirection === 'asc' ? '↑' : '↓'}
                        </span>
                      )}
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody style={{ backgroundColor: 'var(--color-surface)' }}>
              {actualData.map((row, idx) => (
                <tr 
                  key={idx} 
                  className="transition-colors duration-200"
                  style={{ 
                    borderBottom: '1px solid var(--color-border)'
                  }}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.backgroundColor = 'var(--color-border)'
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.backgroundColor = 'var(--color-surface)'
                  }}
                >
                  {keys.map((key) => {
                    const cellKey = `${idx}-${key}`
                    const isCleaning = cleaningCells.has(cellKey)
                    const displayValue = getCellValue(idx, key, row[key])
                    const originalValue = row[key]
                    
                    return (
                      <td key={key} className="px-6 py-4 relative group" style={{
                        fontSize: 'var(--font-size-sm)',
                        color: 'var(--color-text-primary)'
                      }}>
                        <div className="flex items-center justify-between">
                          <div className="max-w-xs truncate flex-1 mr-2">
                            {typeof displayValue === 'object' 
                              ? JSON.stringify(displayValue) 
                              : String(displayValue || '')}
                          </div>
                          
                          {/* Cell Actions */}
                          <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity duration-200 flex-shrink-0">
                            <button
                              onClick={() => handleCopyCell(displayValue)}
                              className="btn btn-sm p-1.5 rounded transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500"
                              style={{
                                backgroundColor: 'var(--color-surface)',
                                border: '1px solid var(--color-border)',
                                color: 'var(--color-text-secondary)'
                              }}
                              onMouseEnter={(e) => {
                                e.currentTarget.style.backgroundColor = 'var(--color-accent)'
                                e.currentTarget.style.color = 'white'
                              }}
                              onMouseLeave={(e) => {
                                e.currentTarget.style.backgroundColor = 'var(--color-surface)'
                                e.currentTarget.style.color = 'var(--color-text-secondary)'
                              }}
                              title="Copy cell value"
                              aria-label={`Copy cell value: ${String(displayValue).substring(0, 50)}${String(displayValue).length > 50 ? '...' : ''}`}
                            >
                              <Copy className="w-4 h-4" />
                            </button>
                            <button
                              onClick={() => handleCleanCell(idx, key, originalValue)}
                              disabled={isCleaning}
                              className="btn btn-sm p-1.5 rounded transition-colors disabled:opacity-50 focus:outline-none focus:ring-2 focus:ring-green-500"
                              style={{
                                backgroundColor: 'var(--color-surface)',
                                border: '1px solid var(--color-border)',
                                color: 'var(--color-text-secondary)'
                              }}
                              onMouseEnter={(e) => {
                                if (!isCleaning) {
                                  e.currentTarget.style.backgroundColor = 'var(--color-success)'
                                  e.currentTarget.style.color = 'white'
                                }
                              }}
                              onMouseLeave={(e) => {
                                if (!isCleaning) {
                                  e.currentTarget.style.backgroundColor = 'var(--color-surface)'
                                  e.currentTarget.style.color = 'var(--color-text-secondary)'
                                }
                              }}
                              title="Clean cell with AI"
                              aria-label={`Clean cell data in ${key} column with AI`}
                            >
                              {isCleaning ? (
                                <Loader2 className="w-4 h-4 animate-spin" />
                              ) : (
                                <Wand2 className="w-4 h-4" />
                              )}
                            </button>
                          </div>
                        </div>
                      </td>
                    )
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )
    }

    // Handle JSON with records (from pandas)
    if (actualData.records && Array.isArray(actualData.records)) {
      const keys = actualData.records.length > 0 ? Object.keys(actualData.records[0]) : []
      return (
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                {keys.map((key) => (
                  <th
                    key={key}
                    className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                    onClick={() => handleSort(key)}
                  >
                    <div className="flex items-center space-x-1">
                      <span>{key}</span>
                      {sortColumn === key && (
                        <span className="text-primary-600">
                          {sortDirection === 'asc' ? '↑' : '↓'}
                        </span>
                      )}
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {actualData.records.map((row: any, idx: number) => (
                <tr key={idx} className="hover:bg-gray-50">
                  {keys.map((key) => {
                    const cellKey = `${idx}-${key}`
                    const isCleaning = cleaningCells.has(cellKey)
                    const displayValue = getCellValue(idx, key, row[key])
                    const originalValue = row[key]
                    
                    return (
                      <td key={key} className="px-6 py-4 text-sm text-gray-900 relative group">
                        <div className="flex items-center justify-between">
                          <div className="max-w-xs truncate flex-1 mr-2">
                            {typeof displayValue === 'object' 
                              ? JSON.stringify(displayValue) 
                              : String(displayValue || '')}
                          </div>
                          
                          {/* Cell Actions - More visible positioning */}
                          <div className="flex space-x-1 opacity-0 group-hover:opacity-100 transition-opacity duration-200 flex-shrink-0">
                            <button
                              onClick={() => handleCopyCell(displayValue)}
                              className="p-1.5 hover:bg-blue-100 rounded text-gray-500 hover:text-blue-600 transition-colors border border-gray-200 hover:border-blue-300"
                              title="Copy cell value"
                            >
                              <Copy className="w-4 h-4" />
                            </button>
                            <button
                              onClick={() => handleCleanCell(idx, key, originalValue)}
                              disabled={isCleaning}
                              className="p-1.5 hover:bg-green-100 rounded text-gray-500 hover:text-green-600 transition-colors border border-gray-200 hover:border-green-300 disabled:opacity-50"
                              title="Clean cell with AI"
                            >
                              {isCleaning ? (
                                <Loader2 className="w-4 h-4 animate-spin" />
                              ) : (
                                <Wand2 className="w-4 h-4" />
                              )}
                            </button>
                          </div>
                        </div>
                      </td>
                    )
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )
    }
    
    // Handle JSON with sections
    if (actualData.sections && Array.isArray(actualData.sections)) {
      return (
        <div className="space-y-6">
          {actualData.sections.map((section: any, idx: number) => (
            <div key={idx} className="border border-gray-200 rounded-lg p-4">
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-lg font-semibold text-gray-900">
                  {section.category}
                </h3>
                <span className="text-sm text-gray-500">
                  {section.count} items
                </span>
              </div>
              <div className="space-y-2">
                {section.items && Array.isArray(section.items) && section.items.map((item: any, itemIdx: number) => (
                  <div
                    key={itemIdx}
                    className="p-3 bg-gray-50 rounded border border-gray-100"
                  >
                    {typeof item === 'object' ? (
                      <pre className="text-sm text-gray-700 whitespace-pre-wrap break-words">
                        {JSON.stringify(item, null, 2)}
                      </pre>
                    ) : (
                      <p className="text-sm text-gray-700">{String(item)}</p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )
    }

    // Fallback: render as JSON
    return (
      <pre className="text-sm text-gray-800 whitespace-pre-wrap break-words">
        {JSON.stringify(actualData, null, 2)}
      </pre>
    )
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-title">Extracted Data</h2>
          <p className="text-caption mt-1">
            {data?.total_items || 0} items extracted
          </p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={handleCopy}
            className="btn btn-secondary flex items-center gap-2"
          >
            {copied ? (
              <>
                <Check className="w-4 h-4" />
                <span>Copied!</span>
              </>
            ) : (
              <>
                <Copy className="w-4 h-4" />
                <span>Copy</span>
              </>
            )}
          </button>
          <button
            onClick={handleDownload}
            className="btn btn-primary flex items-center gap-2"
          >
            <Download className="w-4 h-4" />
            <span>Download</span>
          </button>
        </div>
      </div>

      {/* Search Bar */}
      {processedData && processedData.records && (
        <div className="mb-4">
          <div className="relative">
            <input
              type="search"
              placeholder="Search data..."
              value={searchTerm}
              onChange={(e: any) => setSearchTerm(e.target.value)}
              className="input pl-10"
            />
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5" style={{ color: 'var(--color-text-tertiary)' }} />
          </div>
          {searchTerm && (
            <p className="text-caption mt-2" style={{ color: 'var(--color-text-secondary)' }}>
              Showing {processedData.records.length} of {data.data.records.length} results
            </p>
          )}
        </div>
      )}

      <div className="max-h-[600px] overflow-y-auto">
        {renderData()}
      </div>

      {/* Clean Data Modal */}
      {modalData && (
        <CleanDataModal
          isOpen={modalOpen}
          onClose={() => {
            setModalOpen(false)
            setModalData(null)
          }}
          originalText={modalData.originalText}
          cleanedText={modalData.cleanedText}
          column={modalData.column}
        />
      )}
    </div>
  )
}

