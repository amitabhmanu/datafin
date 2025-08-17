import { API_BASE_URL } from '../config/config';

export interface ConfigurationData {
  [key: string]: any;
}

export interface ConfigurationResponse {
  success: boolean;
  message: string;
  data: ConfigurationData;
}

export interface ConfigurationSummary {
  total_settings: number;
  configured_settings: number;
  configuration_percentage: number;
  last_updated: string;
  backup_count: number;
}

export interface ValidationResult {
  is_valid: boolean;
  errors: string[];
  error_count: number;
}

export class ConfigurationService {
  private baseUrl: string;

  constructor() {
    this.baseUrl = `${API_BASE_URL}/api/config`;
  }

  /**
   * Get current configuration
   */
  async getConfiguration(): Promise<ConfigurationData> {
    try {
      const response = await fetch(`${this.baseUrl}/`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const result: ConfigurationResponse = await response.json();
      if (result.success) {
        return result.data;
      } else {
        throw new Error(result.message || 'Failed to get configuration');
      }
    } catch (error) {
      console.error('Failed to get configuration:', error);
      throw error;
    }
  }

  /**
   * Update configuration
   */
  async updateConfiguration(updates: ConfigurationData): Promise<ConfigurationData> {
    try {
      const response = await fetch(`${this.baseUrl}/update`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ updates }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
      }

      const result: ConfigurationResponse = await response.json();
      if (result.success) {
        return result.data;
      } else {
        throw new Error(result.message || 'Failed to update configuration');
      }
    } catch (error) {
      console.error('Failed to update configuration:', error);
      throw error;
    }
  }

  /**
   * Reset configuration to defaults
   */
  async resetConfiguration(): Promise<ConfigurationData> {
    try {
      const response = await fetch(`${this.baseUrl}/reset`, {
        method: 'POST',
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result: ConfigurationResponse = await response.json();
      if (result.success) {
        return result.data;
      } else {
        throw new Error(result.message || 'Failed to reset configuration');
      }
    } catch (error) {
      console.error('Failed to reset configuration:', error);
      throw error;
    }
  }

  /**
   * Export configuration
   */
  async exportConfiguration(): Promise<{ content: string; filename: string }> {
    try {
      const response = await fetch(`${this.baseUrl}/export`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      if (result.success) {
        return result.data;
      } else {
        throw new Error(result.message || 'Failed to export configuration');
      }
    } catch (error) {
      console.error('Failed to export configuration:', error);
      throw error;
    }
  }

  /**
   * Get configuration summary
   */
  async getConfigurationSummary(): Promise<ConfigurationSummary> {
    try {
      const response = await fetch(`${this.baseUrl}/summary`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result: ConfigurationResponse = await response.json();
      if (result.success) {
        return result.data as ConfigurationSummary;
      } else {
        throw new Error(result.message || 'Failed to get configuration summary');
      }
    } catch (error) {
      console.error('Failed to get configuration summary:', error);
      throw error;
    }
  }

  /**
   * Validate configuration
   */
  async validateConfiguration(): Promise<ValidationResult> {
    try {
      const response = await fetch(`${this.baseUrl}/validate`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      if (result.success) {
        return result.data as ValidationResult;
      } else {
        throw new Error(result.message || 'Failed to validate configuration');
      }
    } catch (error) {
      console.error('Failed to validate configuration:', error);
      throw error;
    }
  }

  /**
   * Check configuration service health
   */
  async checkHealth(): Promise<{ status: string; details: any }> {
    try {
      const response = await fetch(`${this.baseUrl}/health`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      if (result.success) {
        return {
          status: result.data.status,
          details: result.data,
        };
      } else {
        return {
          status: 'unhealthy',
          details: result.data,
        };
      }
    } catch (error) {
      console.error('Failed to check configuration health:', error);
      return {
        status: 'unhealthy',
        details: { error: error instanceof Error ? error.message : 'Unknown error' },
      };
    }
  }

  /**
   * Download configuration as file
   */
  downloadConfiguration(content: string, filename: string): void {
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }
}

// Export singleton instance
export const configService = new ConfigurationService();
