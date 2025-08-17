import { test, expect } from '@playwright/test';

test.describe('DataFin Application Workflow', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the application
    await page.goto('/');
    
    // Wait for the application to load
    await page.waitForSelector('[data-testid="app-container"]', { timeout: 10000 });
  });

  test('should display main navigation and landing page', async ({ page }) => {
    // Check if main navigation elements are present
    await expect(page.locator('nav')).toBeVisible();
    await expect(page.locator('text=DataFin')).toBeVisible();
    
    // Check if main content area is visible
    await expect(page.locator('main')).toBeVisible();
  });

  test('should navigate to client management page', async ({ page }) => {
    // Click on client management link
    await page.click('text=Client Management');
    
    // Wait for navigation and check if we're on the right page
    await page.waitForURL('**/clients');
    await expect(page.locator('text=Client Management')).toBeVisible();
    
    // Check if client management components are present
    await expect(page.locator('text=Add New Client')).toBeVisible();
  });

  test('should create a new client', async ({ page }) => {
    // Navigate to client management
    await page.goto('/clients');
    
    // Click add new client button
    await page.click('text=Add New Client');
    
    // Wait for form to appear
    await expect(page.locator('text=Create New Client')).toBeVisible();
    
    // Fill in client form
    await page.fill('input[name="name"]', 'Test Corporation Ltd.');
    await page.fill('input[name="gstin"]', '27TEST1234A1Z5');
    await page.fill('input[name="pan"]', 'TEST1234A');
    await page.fill('input[name="address"]', '123 Test Street, Test City');
    await page.fill('input[name="email"]', 'test@testcorp.com');
    await page.fill('input[name="phone"]', '+91-22-1234-5678');
    await page.fill('input[name="contact_person"]', 'Mr. Test User');
    
    // Submit form
    await page.click('text=Create Client');
    
    // Wait for success message or redirect
    await expect(page.locator('text=Client created successfully')).toBeVisible({ timeout: 10000 });
  });

  test('should navigate to folder management page', async ({ page }) => {
    // Click on folder management link
    await page.click('text=Folder Management');
    
    // Wait for navigation and check if we're on the right page
    await page.waitForURL('**/folders');
    await expect(page.locator('text=Folder Management')).toBeVisible();
    
    // Check if folder management components are present
    await expect(page.locator('text=Create New Folder')).toBeVisible();
  });

  test('should create a new folder', async ({ page }) => {
    // Navigate to folder management
    await page.goto('/folders');
    
    // Click create new folder button
    await page.click('text=Create New Folder');
    
    // Wait for form to appear
    await expect(page.locator('text=Create New Folder')).toBeVisible();
    
    // Fill in folder form
    await page.fill('input[name="name"]', 'Test Financial Documents');
    await page.fill('textarea[name="description"]', 'Test folder for financial documents');
    
    // Select client (assuming there's a client dropdown)
    await page.selectOption('select[name="client_id"]', 'test-client-123');
    
    // Submit form
    await page.click('text=Create Folder');
    
    // Wait for success message
    await expect(page.locator('text=Folder created successfully')).toBeVisible({ timeout: 10000 });
  });

  test('should navigate to document upload page', async ({ page }) => {
    // Click on document upload link
    await page.click('text=Document Upload');
    
    // Wait for navigation and check if we're on the right page
    await page.waitForURL('**/upload');
    await expect(page.locator('text=Document Upload')).toBeVisible();
    
    // Check if upload components are present
    await expect(page.locator('text=Drop files here')).toBeVisible();
  });

  test('should upload a document', async ({ page }) => {
    // Navigate to document upload
    await page.goto('/upload');
    
    // Create a test file
    const testFile = {
      name: 'test-document.pdf',
      mimeType: 'application/pdf',
      buffer: Buffer.from('Test PDF content')
    };
    
    // Upload file using file input
    await page.setInputFiles('input[type="file"]', testFile);
    
    // Wait for file to be processed
    await expect(page.locator('text=File uploaded successfully')).toBeVisible({ timeout: 15000 });
  });

  test('should navigate to batch processing page', async ({ page }) => {
    // Click on batch processing link
    await page.click('text=Batch Processing');
    
    // Wait for navigation and check if we're on the right page
    await page.waitForURL('**/batch');
    await expect(page.locator('text=Batch Processing')).toBeVisible();
    
    // Check if batch processing components are present
    await expect(page.locator('text=Start New Batch')).toBeVisible();
  });

  test('should start a batch processing job', async ({ page }) => {
    // Navigate to batch processing
    await page.goto('/batch');
    
    // Click start new batch button
    await page.click('text=Start New Batch');
    
    // Wait for form to appear
    await expect(page.locator('text=Create New Batch Job')).toBeVisible();
    
    // Fill in batch job form
    await page.selectOption('select[name="folder_id"]', 'test-folder-123');
    
    // Submit form
    await page.click('text=Start Batch');
    
    // Wait for batch job to start
    await expect(page.locator('text=Batch job started')).toBeVisible({ timeout: 10000 });
  });

  test('should navigate to artifacts page', async ({ page }) => {
    // Click on artifacts link
    await page.click('text=Artifacts');
    
    // Wait for navigation and check if we're on the right page
    await page.waitForURL('**/artifacts');
    await expect(page.locator('text=Artifacts')).toBeVisible();
    
    // Check if artifacts components are present
    await expect(page.locator('text=Processing Results')).toBeVisible();
  });

  test('should view processing logs', async ({ page }) => {
    // Navigate to artifacts page
    await page.goto('/artifacts');
    
    // Check if logs are displayed
    await expect(page.locator('text=Processing Logs')).toBeVisible();
    
    // Check if log entries are present (if any exist)
    const logEntries = page.locator('[data-testid="log-entry"]');
    if (await logEntries.count() > 0) {
      await expect(logEntries.first()).toBeVisible();
    }
  });

  test('should navigate to configuration page', async ({ page }) => {
    // Click on configuration link
    await page.click('text=Configuration');
    
    // Wait for navigation and check if we're on the right page
    await page.waitForURL('**/config');
    await expect(page.locator('text=Configuration')).toBeVisible();
    
    // Check if configuration components are present
    await expect(page.locator('text=Application Settings')).toBeVisible();
  });

  test('should update configuration settings', async ({ page }) => {
    // Navigate to configuration
    await page.goto('/config');
    
    // Find and update a configuration setting
    const settingInput = page.locator('input[name="backend_port"]');
    if (await settingInput.isVisible()) {
      await settingInput.clear();
      await settingInput.fill('5002');
      
      // Save configuration
      await page.click('text=Save Configuration');
      
      // Wait for success message
      await expect(page.locator('text=Configuration saved')).toBeVisible({ timeout: 10000 });
    }
  });

  test('should handle responsive design on mobile', async ({ page }) => {
    // Set mobile viewport
    await page.setViewportSize({ width: 375, height: 667 });
    
    // Check if mobile navigation is working
    await page.click('button[aria-label="Toggle navigation"]');
    
    // Check if mobile menu is visible
    await expect(page.locator('nav[aria-expanded="true"]')).toBeVisible();
    
    // Navigate using mobile menu
    await page.click('text=Client Management');
    await expect(page.locator('text=Client Management')).toBeVisible();
  });

  test('should handle dark mode toggle', async ({ page }) => {
    // Find dark mode toggle
    const darkModeToggle = page.locator('button[aria-label="Toggle dark mode"]');
    
    if (await darkModeToggle.isVisible()) {
      // Click toggle
      await darkModeToggle.click();
      
      // Check if dark mode class is applied
      await expect(page.locator('html')).toHaveClass(/dark/);
      
      // Toggle back to light mode
      await darkModeToggle.click();
      await expect(page.locator('html')).not.toHaveClass(/dark/);
    }
  });

  test('should handle form validation errors', async ({ page }) => {
    // Navigate to client management
    await page.goto('/clients');
    
    // Click add new client button
    await page.click('text=Add New Client');
    
    // Try to submit empty form
    await page.click('text=Create Client');
    
    // Check for validation errors
    await expect(page.locator('text=Company name is required')).toBeVisible();
    await expect(page.locator('text=GSTIN is required')).toBeVisible();
    await expect(page.locator('text=PAN is required')).toBeVisible();
  });

  test('should handle API errors gracefully', async ({ page }) => {
    // Navigate to client management
    await page.goto('/clients');
    
    // Mock API error by setting up a network condition
    await page.route('**/api/v1/clients', route => {
      route.fulfill({
        status: 500,
        contentType: 'application/json',
        body: JSON.stringify({ error: 'Internal server error' })
      });
    });
    
    // Refresh page to trigger API call
    await page.reload();
    
    // Check if error message is displayed
    await expect(page.locator('text=Error loading clients')).toBeVisible();
  });

  test('should handle loading states', async ({ page }) => {
    // Navigate to client management
    await page.goto('/clients');
    
    // Check if loading indicator is shown initially
    await expect(page.locator('text=Loading clients...')).toBeVisible();
    
    // Wait for loading to complete
    await expect(page.locator('text=Loading clients...')).not.toBeVisible({ timeout: 10000 });
  });

  test('should handle search functionality', async ({ page }) => {
    // Navigate to client management
    await page.goto('/clients');
    
    // Wait for clients to load
    await page.waitForSelector('[data-testid="client-item"]', { timeout: 10000 });
    
    // Find search input
    const searchInput = page.locator('input[placeholder*="Search"]');
    
    if (await searchInput.isVisible()) {
      // Type search term
      await searchInput.fill('Test');
      
      // Check if search results are filtered
      await expect(page.locator('[data-testid="client-item"]')).toHaveCount(1);
      
      // Clear search
      await searchInput.clear();
      
      // Check if all clients are shown again
      await expect(page.locator('[data-testid="client-item"]')).toHaveCount(2);
    }
  });

  test('should handle pagination if implemented', async ({ page }) => {
    // Navigate to client management
    await page.goto('/clients');
    
    // Check if pagination controls exist
    const paginationControls = page.locator('[data-testid="pagination"]');
    
    if (await paginationControls.isVisible()) {
      // Click next page
      await page.click('text=Next');
      
      // Check if page changed
      await expect(page.locator('[data-testid="current-page"]')).toContainText('2');
      
      // Click previous page
      await page.click('text=Previous');
      
      // Check if back to first page
      await expect(page.locator('[data-testid="current-page"]')).toContainText('1');
    }
  });

  test('should handle keyboard navigation', async ({ page }) => {
    // Navigate to client management
    await page.goto('/clients');
    
    // Focus on first interactive element
    await page.keyboard.press('Tab');
    
    // Check if focus is visible
    await expect(page.locator(':focus')).toBeVisible();
    
    // Navigate with arrow keys
    await page.keyboard.press('ArrowDown');
    await page.keyboard.press('Enter');
    
    // Check if action was performed (e.g., edit form opened)
    await expect(page.locator('text=Edit Client')).toBeVisible();
  });

  test('should handle accessibility features', async ({ page }) => {
    // Navigate to client management
    await page.goto('/clients');
    
    // Check for proper heading structure
    await expect(page.locator('h1')).toBeVisible();
    
    // Check for proper form labels
    await expect(page.locator('label[for]')).toBeVisible();
    
    // Check for proper button labels
    await expect(page.locator('button[aria-label]')).toBeVisible();
    
    // Check for proper navigation landmarks
    await expect(page.locator('nav')).toBeVisible();
    await expect(page.locator('main')).toBeVisible();
  });

  test('should handle browser back/forward navigation', async ({ page }) => {
    // Navigate to client management
    await page.goto('/clients');
    
    // Navigate to folder management
    await page.goto('/folders');
    
    // Go back
    await page.goBack();
    
    // Check if we're back on client management
    await expect(page.locator('text=Client Management')).toBeVisible();
    
    // Go forward
    await page.goForward();
    
    // Check if we're on folder management
    await expect(page.locator('text=Folder Management')).toBeVisible();
  });

  test('should handle page refresh', async ({ page }) => {
    // Navigate to client management
    await page.goto('/clients');
    
    // Wait for page to load
    await page.waitForSelector('[data-testid="client-item"]', { timeout: 10000 });
    
    // Refresh page
    await page.reload();
    
    // Check if page loads correctly after refresh
    await expect(page.locator('text=Client Management')).toBeVisible();
    await expect(page.locator('[data-testid="client-item"]')).toBeVisible({ timeout: 10000 });
  });
});
