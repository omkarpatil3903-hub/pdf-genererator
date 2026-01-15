import { useState } from 'react';
import { ChevronLeft, ChevronRight, FileText, ClipboardList, Eye } from 'lucide-react';
import { cn } from '../lib/utils';

/**
 * InputSection Component
 * A 3-step form for collecting consultancy input data
 */
const STEPS = [
    {
        id: 1,
        title: 'Client Documents',
        icon: FileText,
        placeholder: 'Paste or describe client-provided documents, company info, financial data, org structure, etc...',
        field: 'client_docs'
    },
    {
        id: 2,
        title: 'Questionnaire',
        icon: ClipboardList,
        placeholder: 'Enter questionnaire responses, client answers to strategic questions, goals, challenges...',
        field: 'questionnaire'
    },
    {
        id: 3,
        title: 'Observations',
        icon: Eye,
        placeholder: 'Add your consultant observations, notes from meetings, insights, recommendations...',
        field: 'observations'
    }
];

export default function InputSection({ formData, setFormData, onAnalyze, isLoading }) {
    const [currentStep, setCurrentStep] = useState(1);

    const handleInputChange = (field, value) => {
        setFormData(prev => ({ ...prev, [field]: value }));
    };

    const goToStep = (step) => {
        if (step >= 1 && step <= 3) {
            setCurrentStep(step);
        }
    };

    const currentStepData = STEPS[currentStep - 1];
    const Icon = currentStepData.icon;

    const canAnalyze = formData.client_docs.trim() || formData.questionnaire.trim() || formData.observations.trim();

    return (
        <div className="bg-white rounded-xl shadow-lg p-6 h-full flex flex-col">
            {/* Step Indicators */}
            <div className="flex items-center justify-center mb-6">
                {STEPS.map((step, index) => (
                    <div key={step.id} className="flex items-center">
                        <button
                            onClick={() => goToStep(step.id)}
                            className={cn(
                                'step-indicator transition-all duration-200',
                                currentStep === step.id && 'active',
                                currentStep > step.id && 'completed',
                                currentStep < step.id && 'pending'
                            )}
                        >
                            {currentStep > step.id ? '✓' : step.id}
                        </button>
                        {index < STEPS.length - 1 && (
                            <div className={cn(
                                'w-12 h-0.5 mx-2 transition-colors duration-200',
                                currentStep > step.id ? 'bg-green-500' : 'bg-slate-200'
                            )} />
                        )}
                    </div>
                ))}
            </div>

            {/* Step Title */}
            <div className="flex items-center gap-3 mb-4">
                <div className="p-2 bg-primary-100 rounded-lg">
                    <Icon className="w-5 h-5 text-primary-600" />
                </div>
                <h2 className="text-xl font-semibold text-slate-800">
                    Step {currentStep}: {currentStepData.title}
                </h2>
            </div>

            {/* Textarea */}
            <div className="flex-1 mb-4">
                <textarea
                    value={formData[currentStepData.field]}
                    onChange={(e) => handleInputChange(currentStepData.field, e.target.value)}
                    placeholder={currentStepData.placeholder}
                    className="input-textarea h-full"
                    disabled={isLoading}
                />
            </div>

            {/* Navigation Buttons */}
            <div className="flex items-center justify-between pt-4 border-t border-slate-200">
                <button
                    onClick={() => goToStep(currentStep - 1)}
                    disabled={currentStep === 1}
                    className={cn(
                        'btn-secondary flex items-center gap-2',
                        currentStep === 1 && 'opacity-50 cursor-not-allowed'
                    )}
                >
                    <ChevronLeft className="w-4 h-4" />
                    Previous
                </button>

                <div className="flex gap-3">
                    {currentStep < 3 ? (
                        <button
                            onClick={() => goToStep(currentStep + 1)}
                            className="btn-primary flex items-center gap-2"
                        >
                            Next
                            <ChevronRight className="w-4 h-4" />
                        </button>
                    ) : (
                        <button
                            onClick={onAnalyze}
                            disabled={!canAnalyze || isLoading}
                            className={cn(
                                'btn-primary flex items-center gap-2',
                                (!canAnalyze || isLoading) && 'opacity-50 cursor-not-allowed'
                            )}
                        >
                            {isLoading ? (
                                <>
                                    <svg className="animate-spin w-4 h-4" viewBox="0 0 24 24">
                                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                                    </svg>
                                    Analyzing...
                                </>
                            ) : (
                                <>
                                    Analyze with AI
                                    <ChevronRight className="w-4 h-4" />
                                </>
                            )}
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
}
