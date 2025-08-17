import React, { useState, useEffect } from 'react';
import { 
  Card, 
  CardContent, 
  CardDescription, 
  CardHeader, 
  CardTitle,
  Button,
  Input,
  Label,
  Switch,
  Tabs, 
  TabsContent, 
  TabsList, 
  TabsTrigger,
  Badge,
  Separator
} from '../components';
import { 
  Settings, 
  Server, 
  FileText, 
  Database, 
  Shield, 
  Zap, 
  Save, 
  RefreshCw,
  CheckCircle,
  AlertCircle,
  Info
} from 'lucide-react';
import { toast } from 'react-hot-toast';
import { configService, ConfigurationData, ConfigurationSummary, ValidationResult } from '../services/configService';

interface ConfigSection {
  title: string;
  description: string;
  icon: React.ReactNode;
  fields: ConfigField[];
}

interface ConfigField {
  key: string;
  label: string;
  description: string;
  type: 'text' | 'number' | 'boolean' | 'select' | 'textarea';
  value: any;
  options?: string[];
  placeholder?: string;
  min?: number;
  max?: number;
  step?: number;
  required?: boolean;
  category: 'api' | 'server' | 'file' | 'ui' | 'features' | 'llm' | 'security' | 'testing';
}

const ConfigPage: React.FC = () => {
  const [configData, setConfigData] = useState<ConfigurationData>({});
  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [validationErrors, setValidationErrors] = useState<string[]>([]);
  const [activeTab, setActiveTab] = useState('general');
  const [configSummary, setConfigSummary] = useState<ConfigurationSummary | null>(null);
  const [healthStatus, setHealthStatus] = useState<string>('unknown');

  useEffect(() => {
    loadConfiguration();
    checkHealth();
  }, []);

  const loadConfiguration = async () => {
    setIsLoading(true);
    try {
      const config = await configService.getConfiguration();
      setConfigData(config);
      
      // Also load summary
      const summary = await configService.getConfigurationSummary();
      setConfigSummary(summary);
      
      toast.success('Configuration loaded successfully');
    } catch (error) {
      console.error('Failed to load configuration:', error);
      toast.error(`Failed to load configuration: ${error instanceof Error ? error.message : 'Backend service unavailable'}`);
      
      // Set empty config to show the form structure even if backend is down
      setConfigData({});
      setConfigSummary(null);
    } finally {
      setIsLoading(false);
    }
  };

  const checkHealth = async () => {
    try {
      const health = await configService.checkHealth();
      setHealthStatus(health.status);
      
      if (health.status === 'unhealthy') {
        toast.error('Configuration service is experiencing issues');
      }
    } catch (error) {
      setHealthStatus('unhealthy');
      toast.error('Cannot connect to configuration service');
    }
  };

  const saveConfiguration = async () => {
    setIsSaving(true);
    try {
      // Validate configuration first
      const validation = await configService.validateConfiguration();
      if (!validation.is_valid) {
        setValidationErrors(validation.errors);
        toast.error(`Configuration validation failed: ${validation.errors.length} errors found`);
        return;
      }

      // Update configuration
      const updatedConfig = await configService.updateConfiguration(configData);
      setConfigData(updatedConfig);
      
      // Reload summary
      const summary = await configService.getConfigurationSummary();
      setConfigSummary(summary);
      
      setValidationErrors([]);
      toast.success('Configuration saved successfully!');
      
      // Refresh health status after successful save
      await checkHealth();
    } catch (error) {
      console.error('Failed to save configuration:', error);
      const errorMessage = error instanceof Error ? error.message : 'Unknown error occurred';
      toast.error(`Failed to save configuration: ${errorMessage}`);
      
      // If it's a validation error from backend, try to get the specific errors
      if (errorMessage.includes('validation failed')) {
        try {
          const validation = await configService.validateConfiguration();
          setValidationErrors(validation.errors);
        } catch (validationError) {
          // If validation also fails, show generic error
          setValidationErrors(['Backend validation service unavailable']);
        }
      }
    } finally {
      setIsSaving(false);
    }
  };

  const resetToDefaults = async () => {
    if (window.confirm('Are you sure you want to reset all configuration to defaults? This action cannot be undone.')) {
      try {
        const defaultConfig = await configService.resetConfiguration();
        setConfigData(defaultConfig);
        
        // Reload summary
        const summary = await configService.getConfigurationSummary();
        setConfigSummary(summary);
        
        // Clear validation errors
        setValidationErrors([]);
        
        toast.success('Configuration reset to defaults successfully');
        
        // Refresh health status after reset
        await checkHealth();
      } catch (error) {
        console.error('Failed to reset configuration:', error);
        const errorMessage = error instanceof Error ? error.message : 'Backend service unavailable';
        toast.error(`Failed to reset configuration: ${errorMessage}`);
      }
    }
  };

  const exportConfiguration = async () => {
    try {
      const exportData = await configService.exportConfiguration();
      configService.downloadConfiguration(exportData.content, exportData.filename);
      toast.success('Configuration exported successfully');
    } catch (error) {
      console.error('Failed to export configuration:', error);
      const errorMessage = error instanceof Error ? error.message : 'Backend service unavailable';
      toast.error(`Failed to export configuration: ${errorMessage}`);
    }
  };

  const handleFieldChange = (key: string, value: any) => {
    setConfigData(prev => ({
      ...prev,
      [key]: value
    }));
  };

  const renderField = (field: ConfigField) => {
    const { key, type, value, placeholder, options, min, max, step, required } = field;
    
    switch (type) {
      case 'text':
      case 'textarea':
        return (
          <Input
            type="text"
            value={value || ''}
            onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleFieldChange(key, e.target.value)}
            placeholder={placeholder}
            required={required}
            className={type === 'textarea' ? 'min-h-[80px]' : ''}
          />
        );
      
      case 'number':
        return (
          <Input
            type="number"
            value={value || ''}
            onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleFieldChange(key, parseFloat(e.target.value) || 0)}
            placeholder={placeholder}
            min={min}
            max={max}
            step={step}
            required={required}
          />
        );
      
      case 'boolean':
        return (
          <Switch
            checked={value || false}
            onCheckedChange={(checked: boolean) => handleFieldChange(key, checked)}
          />
        );
      
      case 'select':
        return (
          <select
            value={value || ''}
            onChange={(e: React.ChangeEvent<HTMLSelectElement>) => handleFieldChange(key, e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {options?.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        );
      
      default:
        return null;
    }
  };

  const configSections: ConfigSection[] = [
    {
      title: 'API Configuration',
      description: 'Configure API endpoints and communication settings',
      icon: <Zap className="h-5 w-5" />,
      fields: [
        {
          key: 'REACT_APP_API_BASE_URL',
          label: 'API Base URL',
          description: 'Base URL for backend API calls',
          type: 'text',
          value: configData['REACT_APP_API_BASE_URL'],
          placeholder: 'http://localhost:5001',
          required: true,
          category: 'api'
        },
        {
          key: 'REACT_APP_WS_BASE_URL',
          label: 'WebSocket Base URL',
          description: 'Base URL for WebSocket connections',
          type: 'text',
          value: configData['REACT_APP_WS_BASE_URL'],
          placeholder: 'ws://localhost:5001',
          required: true,
          category: 'api'
        },
        {
          key: 'REACT_APP_API_TIMEOUT',
          label: 'API Timeout (ms)',
          description: 'Timeout for API requests in milliseconds',
          type: 'number',
          value: configData['REACT_APP_API_TIMEOUT'],
          min: 1000,
          max: 120000,
          step: 1000,
          category: 'api'
        }
      ]
    },
    {
      title: 'Server Configuration',
      description: 'Configure server ports and host settings',
      icon: <Server className="h-5 w-5" />,
      fields: [
        {
          key: 'BACKEND_PORT',
          label: 'Backend Port',
          description: 'Port for the backend server',
          type: 'number',
          value: configData['BACKEND_PORT'],
          min: 1024,
          max: 65535,
          category: 'server'
        },
        {
          key: 'FRONTEND_PORT',
          label: 'Frontend Port',
          description: 'Port for the frontend server',
          type: 'number',
          value: configData['FRONTEND_PORT'],
          min: 1024,
          max: 65535,
          category: 'server'
        }
      ]
    },
    {
      title: 'File Processing',
      description: 'Configure file upload and processing settings',
      icon: <FileText className="h-5 w-5" />,
      fields: [
        {
          key: 'REACT_APP_MAX_FILE_SIZE',
          label: 'Maximum File Size (bytes)',
          description: 'Maximum allowed file size for uploads',
          type: 'number',
          value: configData['REACT_APP_MAX_FILE_SIZE'],
          min: 1024 * 1024, // 1MB
          max: 100 * 1024 * 1024, // 100MB
          step: 1024 * 1024, // 1MB
          category: 'file'
        },
        {
          key: 'REACT_APP_ALLOWED_FILE_TYPES',
          label: 'Allowed File Types',
          description: 'Comma-separated list of allowed file extensions',
          type: 'text',
          value: configData['REACT_APP_ALLOWED_FILE_TYPES'],
          placeholder: '.pdf,.doc,.docx',
          category: 'file'
        },
        {
          key: 'REACT_APP_UPLOAD_TIMEOUT',
          label: 'Upload Timeout (ms)',
          description: 'Timeout for file uploads in milliseconds',
          type: 'number',
          value: configData['REACT_APP_UPLOAD_TIMEOUT'],
          min: 30000,
          max: 600000,
          step: 10000,
          category: 'file'
        }
      ]
    },
    {
      title: 'User Interface',
      description: 'Configure UI behavior and appearance',
      icon: <Settings className="h-5 w-5" />,
      fields: [
        {
          key: 'REACT_APP_DEFAULT_TIMEOUT',
          label: 'Default Timeout (ms)',
          description: 'Default timeout for UI operations',
          type: 'number',
          value: configData['REACT_APP_DEFAULT_TIMEOUT'],
          min: 1000,
          max: 60000,
          step: 1000,
          category: 'ui'
        },
        {
          key: 'REACT_APP_RETRY_ATTEMPTS',
          label: 'Retry Attempts',
          description: 'Number of retry attempts for failed operations',
          type: 'number',
          value: configData['REACT_APP_RETRY_ATTEMPTS'],
          min: 1,
          max: 10,
          category: 'ui'
        },
        {
          key: 'REACT_APP_REFRESH_INTERVAL',
          label: 'Refresh Interval (ms)',
          description: 'Interval for automatic data refresh',
          type: 'number',
          value: configData['REACT_APP_REFRESH_INTERVAL'],
          min: 1000,
          max: 60000,
          step: 1000,
          category: 'ui'
        }
      ]
    },
    {
      title: 'Feature Flags',
      description: 'Enable or disable application features',
      icon: <Zap className="h-5 w-5" />,
      fields: [
        {
          key: 'REACT_APP_ENABLE_WEBSOCKET',
          label: 'Enable WebSocket',
          description: 'Enable real-time WebSocket communication',
          type: 'boolean',
          value: configData['REACT_APP_ENABLE_WEBSOCKET'],
          category: 'features'
        },
        {
          key: 'REACT_APP_ENABLE_REALTIME',
          label: 'Enable Real-time Updates',
          description: 'Enable real-time progress updates',
          type: 'boolean',
          value: configData['REACT_APP_ENABLE_REALTIME'],
          category: 'features'
        },
        {
          key: 'REACT_APP_ENABLE_BATCH',
          label: 'Enable Batch Processing',
          description: 'Enable batch file processing features',
          type: 'boolean',
          value: configData['REACT_APP_ENABLE_BATCH'],
          category: 'features'
        }
      ]
    },
    {
      title: 'LLM Configuration',
      description: 'Configure AI model and processing settings',
      icon: <Zap className="h-5 w-5" />,
      fields: [
        {
          key: 'LLM_TEMPERATURE',
          label: 'LLM Temperature',
          description: 'AI creativity level (0.0 = deterministic, 1.0 = creative)',
          type: 'number',
          value: configData['LLM_TEMPERATURE'],
          min: 0.0,
          max: 1.0,
          step: 0.1,
          category: 'llm'
        },
        {
          key: 'MAX_TOKENS_PER_REQUEST',
          label: 'Max Tokens Per Request',
          description: 'Maximum tokens for LLM requests',
          type: 'number',
          value: configData['MAX_TOKENS_PER_REQUEST'],
          min: 100,
          max: 8000,
          step: 100,
          category: 'llm'
        },
        {
          key: 'DEFAULT_MAX_TOKENS',
          label: 'Default Max Tokens',
          description: 'Default token limit for basic operations',
          type: 'number',
          value: configData['DEFAULT_MAX_TOKENS'],
          min: 100,
          max: 4000,
          step: 100,
          category: 'llm'
        }
      ]
    },
    {
      title: 'Security Settings',
      description: 'Configure security and access control',
      icon: <Shield className="h-5 w-5" />,
      fields: [
        {
          key: 'ENABLE_CORS',
          label: 'Enable CORS',
          description: 'Enable Cross-Origin Resource Sharing',
          type: 'boolean',
          value: configData['ENABLE_CORS'],
          category: 'security'
        },
        {
          key: 'ENABLE_RATE_LIMITING',
          label: 'Enable Rate Limiting',
          description: 'Enable API rate limiting',
          type: 'boolean',
          value: configData['ENABLE_RATE_LIMITING'],
          category: 'security'
        },
        {
          key: 'RATE_LIMIT_REQUESTS_PER_MINUTE',
          label: 'Rate Limit (requests/min)',
          description: 'Maximum requests per minute per user',
          type: 'number',
          value: configData['RATE_LIMIT_REQUESTS_PER_MINUTE'],
          min: 10,
          max: 1000,
          step: 10,
          category: 'security'
        }
      ]
    },
    {
      title: 'Testing & Development',
      description: 'Configure testing and development settings',
      icon: <Database className="h-5 w-5" />,
      fields: [
        {
          key: 'TEST_MODE',
          label: 'Test Mode',
          description: 'Enable test mode for development',
          type: 'boolean',
          value: configData['TEST_MODE'],
          category: 'testing'
        },
        {
          key: 'MOCK_EXTERNAL_SERVICES',
          label: 'Mock External Services',
          description: 'Use mock services for testing',
          type: 'boolean',
          value: configData['MOCK_EXTERNAL_SERVICES'],
          category: 'testing'
        }
      ]
    }
  ];

  const getCategoryColor = (category: string) => {
    const colors: Record<string, string> = {
      api: 'bg-blue-100 text-blue-800',
      server: 'bg-green-100 text-green-800',
      file: 'bg-purple-100 text-purple-800',
      ui: 'bg-yellow-100 text-yellow-800',
      features: 'bg-indigo-100 text-indigo-800',
      llm: 'bg-pink-100 text-pink-800',
      security: 'bg-red-100 text-red-800',
      testing: 'bg-gray-100 text-gray-800'
    };
    return colors[category] || 'bg-gray-100 text-gray-800';
  };

  const getHealthStatusColor = (status: string) => {
    switch (status) {
      case 'healthy':
        return 'text-green-600';
      case 'degraded':
        return 'text-yellow-600';
      case 'unhealthy':
        return 'text-red-600';
      default:
        return 'text-gray-600';
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <RefreshCw className="h-8 w-8 animate-spin mx-auto mb-4" />
          <p>Loading configuration...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Configuration Management</h1>
          <p className="text-gray-600 mt-2">
            Manage application settings and configuration parameters
          </p>
        </div>
        <div className="flex space-x-3">
          <Button
            variant="outline"
            onClick={resetToDefaults}
            disabled={isSaving}
          >
            <RefreshCw className="h-4 w-4 mr-2" />
            Reset to Defaults
          </Button>
          <Button
            variant="outline"
            onClick={exportConfiguration}
            disabled={isSaving}
          >
            <FileText className="h-4 w-4 mr-2" />
            Export Config
          </Button>
          <Button
            onClick={saveConfiguration}
            disabled={isSaving}
          >
            {isSaving ? (
              <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
            ) : (
              <Save className="h-4 w-4 mr-2" />
            )}
            Save Configuration
          </Button>
        </div>
      </div>

      {/* Health Status */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Info className="h-5 w-5 mr-2" />
            Service Health Status
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center space-x-4">
            <div className={`text-lg font-semibold ${getHealthStatusColor(healthStatus)}`}>
              Status: {healthStatus.charAt(0).toUpperCase() + healthStatus.slice(1)}
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={checkHealth}
            >
              <RefreshCw className="h-4 w-4 mr-2" />
              Refresh
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Validation Errors */}
      {validationErrors.length > 0 && (
        <Card className="border-red-200 bg-red-50">
          <CardHeader>
            <CardTitle className="text-red-800 flex items-center">
              <AlertCircle className="h-5 w-5 mr-2" />
              Configuration Validation Errors
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {validationErrors.map((error, index) => (
                <li key={index} className="text-red-700 flex items-center">
                  <AlertCircle className="h-4 w-4 mr-2" />
                  {error}
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      )}

      {/* Configuration Tabs */}
      <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="general">General</TabsTrigger>
          <TabsTrigger value="advanced">Advanced</TabsTrigger>
          <TabsTrigger value="security">Security</TabsTrigger>
          <TabsTrigger value="development">Development</TabsTrigger>
        </TabsList>

        <TabsContent value="general" className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {configSections.slice(0, 3).map((section) => (
              <Card key={section.title}>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    {section.icon}
                    <span className="ml-2">{section.title}</span>
                  </CardTitle>
                  <CardDescription>{section.description}</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  {section.fields.map((field) => (
                    <div key={field.key} className="space-y-2">
                      <div className="flex items-center justify-between">
                        <Label htmlFor={field.key} className="text-sm font-medium">
                          {field.label}
                          {field.required && <span className="text-red-500 ml-1">*</span>}
                        </Label>
                        <Badge className={getCategoryColor(field.category)}>
                          {field.category}
                        </Badge>
                      </div>
                      {renderField(field)}
                      <p className="text-xs text-gray-500">{field.description}</p>
                    </div>
                  ))}
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>

        <TabsContent value="advanced" className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {configSections.slice(3, 5).map((section) => (
              <Card key={section.title}>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    {section.icon}
                    <span className="ml-2">{section.title}</span>
                  </CardTitle>
                  <CardDescription>{section.description}</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  {section.fields.map((field) => (
                    <div key={field.key} className="space-y-2">
                      <div className="flex items-center justify-between">
                        <Label htmlFor={field.key} className="text-sm font-medium">
                          {field.label}
                          {field.required && <span className="text-red-500 ml-1">*</span>}
                        </Label>
                        <Badge className={getCategoryColor(field.category)}>
                          {field.category}
                        </Badge>
                      </div>
                      {renderField(field)}
                      <p className="text-xs text-gray-500">{field.description}</p>
                    </div>
                  ))}
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>

        <TabsContent value="security" className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {configSections.slice(5, 6).map((section) => (
              <Card key={section.title}>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    {section.icon}
                    <span className="ml-2">{section.title}</span>
                  </CardTitle>
                  <CardDescription>{section.description}</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  {section.fields.map((field) => (
                    <div key={field.key} className="space-y-2">
                      <div className="flex items-center justify-between">
                        <Label htmlFor={field.key} className="text-sm font-medium">
                          {field.label}
                          {field.required && <span className="text-red-500 ml-1">*</span>}
                        </Label>
                        <Badge className={getCategoryColor(field.category)}>
                          {field.category}
                        </Badge>
                      </div>
                      {renderField(field)}
                      <p className="text-xs text-gray-500">{field.description}</p>
                    </div>
                  ))}
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>

        <TabsContent value="development" className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {configSections.slice(6).map((section) => (
              <Card key={section.title}>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    {section.icon}
                    <span className="ml-2">{section.title}</span>
                  </CardTitle>
                  <CardDescription>{section.description}</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  {section.fields.map((field) => (
                    <div key={field.key} className="space-y-2">
                      <div className="flex items-center justify-between">
                        <Label htmlFor={field.key} className="text-sm font-medium">
                          {field.label}
                          {field.required && <span className="text-red-500 ml-1">*</span>}
                        </Label>
                        <Badge className={getCategoryColor(field.category)}>
                          {field.category}
                        </Badge>
                      </div>
                      {renderField(field)}
                      <p className="text-xs text-gray-500">{field.description}</p>
                    </div>
                  ))}
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>
      </Tabs>

      {/* Configuration Summary */}
      {configSummary && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center">
              <Info className="h-5 w-5 mr-2" />
              Configuration Summary
            </CardTitle>
            <CardDescription>
              Overview of current configuration status
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
              <div className="text-center">
                <div className="text-2xl font-bold text-blue-600">
                  {configSummary.total_settings}
                </div>
                <div className="text-sm text-gray-600">Total Settings</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-green-600">
                  {configSummary.configured_settings}
                </div>
                <div className="text-sm text-gray-600">Configured</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-yellow-600">
                  {validationErrors.length}
                </div>
                <div className="text-sm text-gray-600">Validation Errors</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-purple-600">
                  {configSummary.configuration_percentage}%
                </div>
                <div className="text-sm text-gray-600">Completion</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-indigo-600">
                  {configSummary.backup_count}
                </div>
                <div className="text-sm text-gray-600">Backups</div>
              </div>
            </div>
            {configSummary.last_updated && (
              <div className="mt-4 text-center text-sm text-gray-500">
                Last updated: {new Date(configSummary.last_updated).toLocaleString()}
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default ConfigPage;
