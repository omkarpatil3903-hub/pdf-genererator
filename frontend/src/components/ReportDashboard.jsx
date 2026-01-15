import { useState } from 'react';
import axios from 'axios';
import { Download, Sparkles, AlertCircle, CheckCircle2 } from 'lucide-react';
import InputSection from './InputSection';
import NapkinPreview from './NapkinPreview';
import { cn } from '../lib/utils';

/**
 * ReportDashboard Component
 * Main container that manages state and API calls
 */
export default function ReportDashboard() {
    // Form data state
    const [formData, setFormData] = useState({
        client_docs: '',
        questionnaire: '',
        observations: ''
    });

    // Analysis result state
    const [analysisData, setAnalysisData] = useState(null);

    // Loading and error states
    const [isAnalyzing, setIsAnalyzing] = useState(false);
    const [isDownloading, setIsDownloading] = useState(false);
    const [error, setError] = useState(null);
    const [success, setSuccess] = useState(null);

    /**
     * Send data to FastAPI backend for analysis
     */
    const handleAnalyze = async () => {
        setIsAnalyzing(true);
        setError(null);
        setSuccess(null);

        try {
            const response = await axios.post('/api/analyze', {
                client_docs: formData.client_docs,
                questionnaire: formData.questionnaire,
                observations: formData.observations
            });

            setAnalysisData(response.data);
            setSuccess('Analysis completed successfully!');

            // Clear success message after 3 seconds
            setTimeout(() => setSuccess(null), 3000);
        } catch (err) {
            console.error('Analysis error:', err);
            setError(err.response?.data?.detail || 'Failed to analyze data. Please try again.');
        } finally {
            setIsAnalyzing(false);
        }
    };

    /**
     * Download PDF report from backend
     */
    const handleDownloadPDF = async () => {
        if (!analysisData) return;

        setIsDownloading(true);
        setError(null);

        try {
            const response = await axios.post('/api/generate-pdf', analysisData, {
                responseType: 'blob'
            });

            // Create blob URL and trigger download
            const blob = new Blob([response.data], { type: 'application/pdf' });
            const url = window.URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = `consultancy-report-${Date.now()}.pdf`;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            window.URL.revokeObjectURL(url);

            setSuccess('PDF downloaded successfully!');
            setTimeout(() => setSuccess(null), 3000);
        } catch (err) {
            console.error('PDF download error:', err);
            setError('Failed to generate PDF. Please try again.');
        } finally {
            setIsDownloading(false);
        }
    };

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-50 via-slate-100 to-slate-50">
            {/* Header */}
            <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
                <div className="max-w-7xl mx-auto px-6 py-4">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                            <div className="p-2 bg-gradient-to-br from-primary-500 to-primary-700 rounded-xl">
                                <Sparkles className="w-6 h-6 text-white" />
                            </div>
                            <div>
                                <h1 className="text-xl font-bold text-slate-900">Consultancy AI</h1>
                                <p className="text-sm text-slate-500">Strategic Analysis Platform</p>
                            </div>
                        </div>

                        {/* Download Button */}
                        {analysisData && (
                            <button
                                onClick={handleDownloadPDF}
                                disabled={isDownloading}
                                className={cn(
                                    'btn-primary flex items-center gap-2',
                                    isDownloading && 'opacity-50 cursor-not-allowed'
                                )}
                            >
                                {isDownloading ? (
                                    <>
                                        <svg className="animate-spin w-4 h-4" viewBox="0 0 24 24">
                                            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                                            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                                        </svg>
                                        Generating...
                                    </>
                                ) : (
                                    <>
                                        <Download className="w-4 h-4" />
                                        Download PDF
                                    </>
                                )}
                            </button>
                        )}
                    </div>
                </div>
            </header>

            {/* Notifications */}
            {error && (
                <div className="max-w-7xl mx-auto px-6 pt-4">
                    <div className="flex items-center gap-2 p-4 bg-red-50 border border-red-200 text-red-700 rounded-lg animate-fade-in">
                        <AlertCircle className="w-5 h-5 flex-shrink-0" />
                        <span>{error}</span>
                        <button
                            onClick={() => setError(null)}
                            className="ml-auto text-red-500 hover:text-red-700"
                        >
                            ✕
                        </button>
                    </div>
                </div>
            )}

            {success && (
                <div className="max-w-7xl mx-auto px-6 pt-4">
                    <div className="flex items-center gap-2 p-4 bg-green-50 border border-green-200 text-green-700 rounded-lg animate-fade-in">
                        <CheckCircle2 className="w-5 h-5 flex-shrink-0" />
                        <span>{success}</span>
                    </div>
                </div>
            )}

            {/* Main Content - Two Column Layout */}
            <main className="max-w-7xl mx-auto px-6 py-8">
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 h-[calc(100vh-200px)]">
                    {/* Left Column - Input */}
                    <div className="h-full">
                        <InputSection
                            formData={formData}
                            setFormData={setFormData}
                            onAnalyze={handleAnalyze}
                            isLoading={isAnalyzing}
                        />
                    </div>

                    {/* Right Column - Preview */}
                    <div className="h-full overflow-y-auto pr-2">
                        <div className="sticky top-0 bg-slate-50/80 backdrop-blur-sm pb-4 mb-4 z-10">
                            <h2 className="sketch-title text-2xl text-slate-700 flex items-center gap-2">
                                ✨ Live Napkin Preview
                            </h2>
                        </div>
                        <NapkinPreview analysisData={analysisData} />
                    </div>
                </div>
            </main>

            {/* Footer */}
            <footer className="fixed bottom-0 left-0 right-0 bg-white/80 backdrop-blur-sm border-t border-slate-200 py-3">
                <div className="max-w-7xl mx-auto px-6">
                    <p className="text-center text-sm text-slate-500">
                        Powered by Google Gemini AI • Napkin-Style Visualization
                    </p>
                </div>
            </footer>
        </div>
    );
}
