# DataFin - Financial Statement Processing Agent - React Frontend

A modern, responsive React frontend for the DataFin LangGraph Financial Statement Processing Agent. This application provides an intuitive user interface for uploading financial statement PDF documents, entering passwords, tracking processing progress, and viewing extracted data.

## Features

- 🎯 **Modern UI/UX**: Clean, responsive design with Tailwind CSS
- 📁 **Drag & Drop Upload**: Easy PDF file upload with validation
- 🔐 **Password Support**: Handle encrypted PDFs seamlessly
- 📊 **Real-time Progress**: Live updates during processing
- 📋 **Structured Results**: Organized display of extracted data
- 💾 **Export Functionality**: Download results as JSON
- 📱 **Mobile Responsive**: Works on all device sizes
- ⚡ **Fast & Efficient**: Optimized React components

## Tech Stack

- **React 18** - Modern React with hooks
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Utility-first CSS framework
- **React Dropzone** - File upload handling
- **React Hot Toast** - Beautiful notifications
- **Lucide React** - Modern icon library

## Installation

1. **Navigate to the frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start the development server**:
   ```bash
   npm start
   ```

4. **Open your browser** and navigate to `http://localhost:3000`

## Usage

### 1. Upload PDF Document
- Drag and drop a PDF file onto the upload area
- Or click to browse and select a file
- Maximum file size: 50MB
- Only PDF files are accepted

### 2. Enter Password (if needed)
- If your PDF is encrypted, enter the password
- Leave blank if the PDF is not password-protected

### 3. Process Document
- Click "Process Document" to start the extraction
- The agent will analyze the document structure
- Real-time progress updates will be shown

### 4. View Results
- **Extracted Data**: View the structured data extracted from your PDF
- **Processing Info**: See metadata about the processing steps
- **Extraction Strategy**: Understand how the agent processed your document

### 5. Export Results
- Copy individual fields to clipboard
- Download the complete results as JSON
- View processing statistics and validation results

## Project Structure

```
frontend/
├── public/
│   └── index.html          # HTML template
├── src/
│   ├── components/         # React components
│   │   ├── DocumentUpload.tsx      # File upload component
│   │   ├── ProcessingStatus.tsx    # Progress tracking
│   │   └── ResultsDisplay.tsx      # Results display
│   ├── types/              # TypeScript type definitions
│   │   └── index.ts
│   ├── App.tsx             # Main application component
│   ├── index.tsx           # React entry point
│   └── index.css           # Tailwind CSS and custom styles
├── package.json            # Dependencies and scripts
├── tailwind.config.js      # Tailwind configuration
├── postcss.config.js       # PostCSS configuration
└── README.md               # This file
```

## Available Scripts

- `npm start` - Start development server
- `npm run build` - Build for production
- `npm test` - Run tests
- `npm run eject` - Eject from Create React App

## Customization

### Styling
- Modify `tailwind.config.js` to customize colors and theme
- Update `src/index.css` for custom component styles
- Use Tailwind utility classes for rapid UI development

### Components
- Each component is modular and can be easily modified
- Add new features by extending existing components
- Implement new UI patterns following the established design system

### Integration
- The frontend is designed to integrate with your Python backend
- Update the API calls in `DocumentUpload.tsx` to connect to your agent
- Implement real-time progress updates using WebSockets or polling

## Development

### Adding New Features
1. Create new components in `src/components/`
2. Add TypeScript types in `src/types/`
3. Update the main App component as needed
4. Test thoroughly before committing

### Code Style
- Use TypeScript for all new code
- Follow React best practices and hooks patterns
- Maintain consistent component structure
- Use Tailwind CSS for styling

## Deployment

### Build for Production
```bash
npm run build
```

### Deploy to Static Hosting
The built files in `build/` can be deployed to:
- Netlify
- Vercel
- GitHub Pages
- Any static file hosting service

### Environment Variables
Create a `.env` file in the frontend directory for any environment-specific configuration:

```bash
REACT_APP_API_URL=http://localhost:8000
REACT_APP_ENVIRONMENT=development
```

## Troubleshooting

### Common Issues

1. **Dependencies not installing**:
   ```bash
   rm -rf node_modules package-lock.json
   npm install
   ```

2. **Tailwind CSS not working**:
   - Ensure PostCSS is configured correctly
   - Check that Tailwind is imported in `index.css`

3. **Build errors**:
   - Check TypeScript compilation
   - Verify all imports are correct
   - Ensure all required dependencies are installed

### Getting Help

- Check the browser console for JavaScript errors
- Verify all dependencies are correctly installed
- Ensure Node.js version is compatible (v16+ recommended)

## Contributing

1. Follow the existing code structure
2. Add TypeScript types for new features
3. Test thoroughly before submitting changes
4. Maintain consistent styling with Tailwind CSS

## License

This project follows the same license as the main DataFin project.
