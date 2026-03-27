'use client'

import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { uploadDocument } from '@/lib/api'
import {
  CloudArrowUpIcon,
  CheckCircleIcon,
  XCircleIcon,
  DocumentIcon,
} from '@heroicons/react/24/outline'
import clsx from 'clsx'

interface UploadItem {
  file: File
  status: 'uploading' | 'success' | 'error'
  error?: string
}

interface DocumentUploaderProps {
  processId: string
  onUploadSuccess: () => void
}

export default function DocumentUploader({ processId, onUploadSuccess }: DocumentUploaderProps) {
  const [uploads, setUploads] = useState<UploadItem[]>([])

  const handleFiles = useCallback(
    async (acceptedFiles: File[]) => {
      const newItems: UploadItem[] = acceptedFiles.map((file) => ({
        file,
        status: 'uploading',
      }))

      setUploads((prev) => [...newItems, ...prev])

      for (const item of newItems) {
        try {
          await uploadDocument(processId, item.file)
          setUploads((prev) =>
            prev.map((u) =>
              u.file === item.file ? { ...u, status: 'success' } : u,
            ),
          )
          onUploadSuccess()
        } catch {
          setUploads((prev) =>
            prev.map((u) =>
              u.file === item.file
                ? { ...u, status: 'error', error: 'Erro ao enviar arquivo' }
                : u,
            ),
          )
        }
      }
    },
    [processId, onUploadSuccess],
  )

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: handleFiles,
    accept: {
      'application/pdf': ['.pdf'],
      'image/png': ['.png'],
      'image/jpeg': ['.jpg', '.jpeg'],
    },
    multiple: true,
  })

  return (
    <div className="space-y-4">
      <div
        {...getRootProps()}
        className={clsx(
          'border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors duration-200',
          isDragActive
            ? 'border-blue-400 bg-blue-50'
            : 'border-gray-300 bg-gray-50 hover:border-blue-400 hover:bg-blue-50',
        )}
      >
        <input {...getInputProps()} />
        <CloudArrowUpIcon className="mx-auto h-10 w-10 text-gray-400 mb-3" />
        {isDragActive ? (
          <p className="text-sm font-medium text-blue-600">Solte os arquivos aqui...</p>
        ) : (
          <>
            <p className="text-sm font-medium text-gray-700">
              Arraste arquivos aqui ou clique para selecionar
            </p>
            <p className="text-xs text-gray-400 mt-1">
              Formatos aceitos: PDF, PNG, JPG, JPEG
            </p>
          </>
        )}
      </div>

      {uploads.length > 0 && (
        <div className="space-y-2">
          {uploads.map((item, idx) => (
            <div
              key={idx}
              className={clsx(
                'flex items-center gap-3 p-3 rounded-lg border text-sm',
                item.status === 'uploading' && 'bg-blue-50 border-blue-200',
                item.status === 'success' && 'bg-green-50 border-green-200',
                item.status === 'error' && 'bg-red-50 border-red-200',
              )}
            >
              <DocumentIcon className="h-5 w-5 text-gray-400 flex-shrink-0" />
              <span className="flex-1 truncate text-gray-700">{item.file.name}</span>
              <span className="text-xs text-gray-500 flex-shrink-0">
                {(item.file.size / 1024).toFixed(0)} KB
              </span>
              {item.status === 'uploading' && (
                <svg
                  className="h-4 w-4 animate-spin text-blue-500 flex-shrink-0"
                  fill="none"
                  viewBox="0 0 24 24"
                >
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
                </svg>
              )}
              {item.status === 'success' && (
                <CheckCircleIcon className="h-5 w-5 text-green-500 flex-shrink-0" />
              )}
              {item.status === 'error' && (
                <div className="flex items-center gap-1 flex-shrink-0">
                  <XCircleIcon className="h-5 w-5 text-red-500" />
                  <span className="text-xs text-red-600">{item.error}</span>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
