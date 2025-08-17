import React from 'react';
import { FaTwitter, FaLinkedin, FaGithub, FaEnvelope, FaShieldAlt, FaFileAlt, FaQuestionCircle, FaChartLine, FaDatabase, FaRobot } from 'react-icons/fa';

const Footer: React.FC = () => {
  return (
    <footer className="bg-gray-900 border-t border-gray-700 mt-auto">
      <div className="max-w-7xl mx-auto px-6 py-4">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {/* DataFin Section */}
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <div className="w-5 h-5 flex items-center justify-center">
                <div className="relative">
                  {FaChartLine({ size: 14, color: "#ffffff" })}
                  {FaFileAlt({ size: 10, color: "#e5e7eb" })}
                </div>
              </div>
              <h3 className="text-sm font-semibold text-white">DataFin</h3>
            </div>
            <p className="text-xs text-gray-300 leading-tight">
              Your intelligent financial statement processing agent powered by AI. 
              Extract, analyze, and process financial documents with advanced ML and NLP.
            </p>
            <div className="flex gap-3 pt-1">
              <a 
                href="https://twitter.com/datafin" 
                target="_blank" 
                rel="noopener noreferrer" 
                title="Follow us on Twitter"
                className="text-gray-400 hover:text-blue-400 transition-colors duration-200"
              >
                {FaTwitter({ size: 16 })}
              </a>
              <a 
                href="https://linkedin.com/company/datafin" 
                target="_blank" 
                rel="noopener noreferrer" 
                title="Connect on LinkedIn"
                className="text-gray-400 hover:text-blue-400 transition-colors duration-200"
              >
                {FaLinkedin({ size: 16 })}
              </a>
              <a 
                href="https://github.com/datafin" 
                target="_blank" 
                rel="noopener noreferrer" 
                title="View on GitHub"
                className="text-gray-400 hover:text-blue-400 transition-colors duration-200"
              >
                {FaGithub({ size: 16 })}
              </a>
              <a 
                href="mailto:support@datafin.com" 
                title="Contact Support"
                className="text-gray-400 hover:text-blue-400 transition-colors duration-200"
              >
                {FaEnvelope({ size: 16 })}
              </a>
            </div>
          </div>

                     {/* Quick Links */}
           <div className="space-y-2">
             <h3 className="text-sm font-semibold text-white">Quick Links</h3>
             <div className="space-y-1">
               <a href="/batch-processing" className="flex items-center gap-2 text-xs text-gray-300 hover:text-blue-400 transition-colors duration-200">
                 {FaDatabase({ size: 12 })} Batch Processing
               </a>
               <a href="/clients" className="flex items-center gap-2 text-xs text-gray-300 hover:text-blue-400 transition-colors duration-200">
                 {FaFileAlt({ size: 12 })} Client Management
               </a>
               <a href="/folders" className="flex items-center gap-2 text-xs text-gray-300 hover:text-blue-400 transition-colors duration-200">
                 {FaChartLine({ size: 12 })} Document Folders
               </a>
             </div>
           </div>

          {/* Legal & Security */}
          <div className="space-y-2">
            <h3 className="text-sm font-semibold text-white">Legal & Security</h3>
            <div className="space-y-1">
              <a href="/privacy" className="text-xs text-gray-300 hover:text-blue-400 transition-colors duration-200">Privacy Policy</a>
              <a href="/terms" className="text-xs text-gray-300 hover:text-blue-400 transition-colors duration-200">Terms of Service</a>
              <a href="/disclaimer" className="text-xs text-gray-300 hover:text-blue-400 transition-colors duration-200">Disclaimer</a>
              <a href="/security" className="flex items-center gap-2 text-xs text-gray-300 hover:text-blue-400 transition-colors duration-200">
                {FaShieldAlt({ size: 12 })} Security
              </a>
            </div>
          </div>

          {/* Contact & Social */}
          <div className="space-y-2">
            <h3 className="text-sm font-semibold text-white">Get in Touch</h3>
            <div className="space-y-1">
              <p className="text-xs text-gray-300">support@datafin.com</p>
              <p className="text-xs text-gray-300">+1 (555) 123-4567</p>
              <div className="flex gap-2 pt-1">
                <a href="/feedback" className="text-xs text-blue-400 hover:text-blue-300">Feedback</a>
                <span className="text-gray-500">|</span>
                <a href="/status" className="text-xs text-blue-400 hover:text-blue-300">Status</a>
              </div>
            </div>
          </div>
        </div>
        
        {/* Copyright Section */}
        <div className="border-t border-gray-700 mt-4 pt-3 text-center">
          <p className="text-xs text-gray-300">
            &copy; 2024 DataFin. All rights reserved. | Made with ❤️ for better financial data processing
          </p>
          <p className="text-xs text-gray-400 mt-1">
            This tool is for financial data processing and analysis purposes only. 
            Please ensure compliance with relevant financial regulations.
          </p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
