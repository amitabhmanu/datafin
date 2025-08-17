import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { FaArrowLeft, FaFile, FaFileAlt, FaDownload, FaEye, FaCog, FaCheckCircle, FaTimesCircle } from 'react-icons/fa';
import { IconType } from 'react-icons';

interface ProcessingArtifact {
  id: string;
  file_id: string;
  artifact_type: string;
  file_path: string;
  file_size: number;
  metadata: any;
  created_at: string;
  processing_step: string;
  chunk_index?: number;
  extraction_confidence?: number;
}

interface ProcessingSummary {
  file_id: string;
  total_artifacts: number;
  chunks: any[];
  extracted_data: any[];
  consolidated_data: any;
  total_size_bytes: number;
}

const ArtifactsPage: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [artifacts, setArtifacts] = useState<ProcessingArtifact[]>([]);
  const [summary, setSummary] = useState<ProcessingSummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedArtifact, setSelectedArtifact] = useState<ProcessingArtifact | null>(null);
  const [artifactContent, setArtifactContent] = useState<any>(null);

  const { selectedFile, selectedFolder, selectedClient } = location.state || {};

  useEffect(() => {
    if (selectedFile) {
      fetchArtifacts();
      fetchProcessingSummary();
    }
  }, [selectedFile]);

  const fetchArtifacts = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch(`/api/files/${selectedFile}/artifacts`);
      if (!response.ok) {
        throw new Error('Failed to fetch artifacts');
      }
      
      const data = await response.json();
      setArtifacts(data.artifacts);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch artifacts');
    } finally {
      setLoading(false);
    }
  };

  const fetchProcessingSummary = async () => {
    try {
      const response = await fetch(`/api/files/${selectedFile}/artifacts/summary`);
      if (!response.ok) {
        throw new Error('Failed to fetch processing summary');
      }
      
      const data = await response.json();
      setSummary(data);
    } catch (err) {
      console.error('Failed to fetch processing summary:', err);
    }
  };

  const handleViewArtifactContent = async (artifact: ProcessingArtifact) => {
    try {
      const response = await fetch(`/api/files/${selectedFile}/artifacts/${artifact.id}/content`);
      if (!response.ok) {
        throw new Error('Failed to fetch artifact content');
      }
      
      const data = await response.json();
      setSelectedArtifact(artifact);
      setArtifactContent(data.content);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch artifact content');
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const getArtifactIcon = (artifactType: string): IconType => {
    switch (artifactType) {
      case 'chunk':
        return FaFile;
      case 'extracted_data':
        return FaFileAlt;
      case 'consolidated':
        return FaCheckCircle;
      default:
        return FaFile;
    }
  };

  const getArtifactColor = (artifactType: string) => {
    switch (artifactType) {
      case 'chunk':
        return 'text-blue-600';
      case 'extracted_data':
        return 'text-green-600';
      case 'consolidated':
        return 'text-purple-600';
      default:
        return 'text-gray-600';
    }
  };

  const getArtifactBgColor = (artifactType: string) => {
    switch (artifactType) {
      case 'chunk':
        return 'bg-blue-50';
      case 'extracted_data':
        return 'bg-green-50';
      case 'consolidated':
        return 'bg-purple-50';
      default:
        return 'bg-gray-50';
    }
  };

  if (!selectedFile) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="text-center">
          {FaFile({ className: "mx-auto h-12 w-12 text-gray-400 mb-4" })}
          <h3 className="text-lg font-medium text-gray-900 mb-2">No File Selected</h3>
          <p className="text-gray-500">Please select a file to view its processing artifacts.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <button
            onClick={() => navigate(-1)}
            className="p-2 text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-lg transition-colors"
            title="Go back"
          >
            {FaArrowLeft({ size: 20 })}
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Processing Artifacts</h1>
            <p className="text-sm text-gray-600">
              View chunks, extracted data, and consolidated results for the selected file
            </p>
          </div>
        </div>
      </div>

      {/* Processing Summary */}
      {summary && (
        <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Processing Summary</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">{summary.total_artifacts}</div>
              <div className="text-sm text-gray-600">Total Artifacts</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">{summary.chunks.length}</div>
              <div className="text-sm text-gray-600">PDF Chunks</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-purple-600">{summary.extracted_data.length}</div>
              <div className="text-sm text-gray-600">Extracted Data</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-indigo-600">{formatFileSize(summary.total_size_bytes)}</div>
              <div className="text-sm text-gray-600">Total Size</div>
            </div>
          </div>
        </div>
      )}

      {/* Artifacts List */}
      <div className="bg-white rounded-xl shadow-lg border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900">Processing Artifacts</h2>
        </div>
        
        {loading ? (
          <div className="p-8 text-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
            <span className="text-gray-600">Loading artifacts...</span>
          </div>
        ) : error ? (
          <div className="p-8 text-center">
            {FaTimesCircle({ className: "mx-auto h-12 w-12 text-red-400 mb-4" })}
            <h3 className="text-lg font-medium text-gray-900 mb-2">Error Loading Artifacts</h3>
            <p className="text-gray-500">{error}</p>
          </div>
                 ) : artifacts.length === 0 ? (
           <div className="p-8 text-center">
             {FaFile({ className: "mx-auto h-12 w-12 text-gray-400 mb-4" })}
             <h3 className="text-lg font-medium text-gray-900 mb-2">No Artifacts Found</h3>
             <p className="text-gray-500">This file hasn't been processed yet or no artifacts were generated.</p>
           </div>
        ) : (
          <div className="divide-y divide-gray-200">
            {artifacts.map((artifact) => {
              const IconComponent = getArtifactIcon(artifact.artifact_type);
              return (
                <div key={artifact.id} className="p-6 hover:bg-gray-50 transition-colors">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-4">
                      <div className={`p-3 rounded-lg ${getArtifactBgColor(artifact.artifact_type)}`}>
                        {IconComponent({ className: `h-6 w-6 ${getArtifactColor(artifact.artifact_type)}` })}
                      </div>
                      <div>
                        <h3 className="text-lg font-medium text-gray-900 capitalize">
                          {artifact.artifact_type.replace('_', ' ')}
                          {artifact.chunk_index !== undefined && ` #${artifact.chunk_index}`}
                        </h3>
                        <p className="text-sm text-gray-600">
                          {artifact.processing_step} • {formatFileSize(artifact.file_size)}
                        </p>
                        <p className="text-xs text-gray-500">
                          Created: {new Date(artifact.created_at).toLocaleString()}
                        </p>
                        {artifact.extraction_confidence && (
                          <p className="text-xs text-green-600">
                            Confidence: {(artifact.extraction_confidence * 100).toFixed(1)}%
                          </p>
                        )}
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <button
                        onClick={() => handleViewArtifactContent(artifact)}
                        className="p-2 text-blue-600 hover:text-blue-800 hover:bg-blue-50 rounded-lg transition-colors"
                        title="View content"
                      >
                        {FaEye({ size: 16 })}
                      </button>
                      <button
                        onClick={() => window.open(`/api/files/${selectedFile}/artifacts/${artifact.id}/content`, '_blank')}
                        className="p-2 text-green-600 hover:text-green-800 hover:bg-green-50 rounded-lg transition-colors"
                        title="Download"
                      >
                        {FaDownload({ size: 16 })}
                      </button>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Artifact Content Modal */}
      {selectedArtifact && artifactContent && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-center p-6 border-b border-gray-200">
              <div className="flex items-center space-x-3">
                <div className={`p-2 rounded-lg ${getArtifactBgColor(selectedArtifact.artifact_type)}`}>
                  {(() => {
                    const ModalIconComponent = getArtifactIcon(selectedArtifact.artifact_type);
                    return ModalIconComponent({ className: `h-5 w-5 ${getArtifactColor(selectedArtifact.artifact_type)}` });
                  })()}
                </div>
                <h3 className="text-xl font-bold text-gray-900">
                  {selectedArtifact.artifact_type.replace('_', ' ').toUpperCase()}
                  {selectedArtifact.chunk_index !== undefined && ` #${selectedArtifact.chunk_index}`}
                </h3>
              </div>
              <button
                onClick={() => {
                  setSelectedArtifact(null);
                  setArtifactContent(null);
                }}
                className="text-gray-400 hover:text-gray-600 hover:bg-gray-100 p-2 rounded-lg transition-colors"
              >
                {FaTimesCircle({ size: 20 })}
              </button>
            </div>
            
            <div className="p-6">
                           {selectedArtifact.artifact_type === 'chunk' ? (
               <div className="text-center">
                 {FaFile({ className: "mx-auto h-16 w-16 text-gray-400 mb-4" })}
                 <p className="text-gray-600">PDF chunk content (binary data)</p>
                 <p className="text-sm text-gray-500 mt-2">
                   Size: {formatFileSize(selectedArtifact.file_size)}
                 </p>
               </div>
              ) : (
                <div>
                  <h4 className="text-lg font-semibold text-gray-900 mb-4">JSON Content</h4>
                  <pre className="bg-gray-50 p-4 rounded-lg overflow-x-auto text-sm">
                    {JSON.stringify(artifactContent, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ArtifactsPage;
