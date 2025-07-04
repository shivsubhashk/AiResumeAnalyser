import React from 'react';

interface ATSReportProps {
  atsData: any;
  isLoading?: boolean;
}

interface CategoryCheck {
  id: string;
  name: string;
  status: 'pass' | 'fail' | 'warning';
  description: string;
  tip: string;
  impact: string;
}

interface Category {
  name: string;
  score: number;
  checks: CategoryCheck[];
  color: string;
}

const JobscanATSReport: React.FC<ATSReportProps> = ({ atsData, isLoading = false }) => {
  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded mb-4"></div>
          <div className="space-y-3">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="h-4 bg-gray-200 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (!atsData) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center text-gray-500">
        No ATS analysis data available
      </div>
    );
  }

  // Extract data from the comprehensive ATS analysis
  const overallScore = atsData.overall_ats_score || 0;
  const complianceAnalysis = atsData.compliance_analysis || {};
  const sectionAnalysis = atsData.section_analysis || {};
  const detailedChecks = complianceAnalysis.detailed_checks || {};

  // Create Jobscan-style categories
  const categories: Category[] = [
    {
      name: 'Searchability',
      score: Math.round((detailedChecks.formatting?.score || 0) * 100),
      color: 'blue',
      checks: [
        {
          id: 'no_tables',
          name: 'No Tables or Images',
          status: detailedChecks.formatting?.no_tables?.passed ? 'pass' : 'fail',
          description: 'Resume uses ATS-friendly formatting without tables or images',
          tip: 'Remove any tables, charts, or images. Use simple text formatting instead.',
          impact: 'High'
        },
        {
          id: 'clear_headers',
          name: 'Clear Section Headers',
          status: detailedChecks.formatting?.clear_headers?.passed ? 'pass' : 'fail',
          description: 'Uses standard section headers that ATS systems recognize',
          tip: 'Use standard headers like "Experience", "Education", "Skills"',
          impact: 'Medium'
        }
      ]
    },
    {
      name: 'Hard Skills',
      score: Math.round((detailedChecks.content?.score || 0) * 100),
      color: 'green',
      checks: [
        {
          id: 'keyword_matching',
          name: 'Keyword Optimization',
          status: (detailedChecks.content?.keyword_matching?.score || 0) > 0.7 ? 'pass' : 
                 (detailedChecks.content?.keyword_matching?.score || 0) > 0.5 ? 'warning' : 'fail',
          description: 'Resume contains relevant keywords from job description',
          tip: 'Add specific skills and technologies mentioned in the job posting',
          impact: 'High'
        },
        {
          id: 'skill_density',
          name: 'Skill Density',
          status: (detailedChecks.content?.skill_density?.score || 0) > 0.6 ? 'pass' : 'fail',
          description: 'Resume has good balance of skills and experience',
          tip: 'Include both technical skills and soft skills relevant to the role',
          impact: 'Medium'
        }
      ]
    },
    {
      name: 'Experience',
      score: Math.round((sectionAnalysis.experience?.score || 0)),
      color: 'purple',
      checks: [
        {
          id: 'action_verbs',
          name: 'Action Verbs',
          status: (detailedChecks.content?.action_verbs?.score || 0) > 0.5 ? 'pass' : 'fail',
          description: 'Uses strong action verbs to describe achievements',
          tip: 'Start bullet points with action verbs like "Developed", "Implemented", "Led"',
          impact: 'Medium'
        },
        {
          id: 'quantified_results',
          name: 'Quantified Results',
          status: (detailedChecks.content?.quantified_impact?.score || 0) > 0.3 ? 'pass' : 'fail',
          description: 'Includes measurable achievements and results',
          tip: 'Add specific numbers, percentages, and metrics to your achievements',
          impact: 'High'
        }
      ]
    },
    {
      name: 'Formatting',
      score: Math.round((detailedChecks.formatting?.score || 0) * 100),
      color: 'orange',
      checks: [
        {
          id: 'file_format',
          name: 'File Format',
          status: detailedChecks.file_format?.supported_format?.passed ? 'pass' : 'warning',
          description: 'Uses ATS-compatible file format',
          tip: 'Use .docx or .pdf format for best ATS compatibility',
          impact: 'Medium'
        },
        {
          id: 'no_buzzwords',
          name: 'No Buzzwords',
          status: (detailedChecks.content?.no_buzzwords?.score || 0) > 0.7 ? 'pass' : 'warning',
          description: 'Avoids overused buzzwords and phrases',
          tip: 'Replace generic terms with specific, relevant keywords',
          impact: 'Low'
        }
      ]
    }
  ];

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'pass':
        return (
          <div className="w-6 h-6 bg-green-100 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4 text-green-600" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
            </svg>
          </div>
        );
      case 'fail':
        return (
          <div className="w-6 h-6 bg-red-100 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4 text-red-600" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
            </svg>
          </div>
        );
      case 'warning':
        return (
          <div className="w-6 h-6 bg-yellow-100 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4 text-yellow-600" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
            </svg>
          </div>
        );
      default:
        return null;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pass': return 'text-green-600';
      case 'fail': return 'text-red-600';
      case 'warning': return 'text-yellow-600';
      default: return 'text-gray-600';
    }
  };

  const getCategoryColor = (color: string) => {
    switch (color) {
      case 'blue': return 'bg-blue-500';
      case 'green': return 'bg-green-500';
      case 'purple': return 'bg-purple-500';
      case 'orange': return 'bg-orange-500';
      default: return 'bg-gray-500';
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreBgColor = (score: number) => {
    if (score >= 80) return 'bg-green-100';
    if (score >= 60) return 'bg-yellow-100';
    return 'bg-red-100';
  };

  return (
    <div className="space-y-6">
      {/* Overall Score */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-2">ATS Optimization Score</h2>
          <div className={`text-6xl font-bold ${getScoreColor(overallScore)} mb-4`}>
            {Math.round(overallScore)}%
          </div>
          
          {/* Progress Bar */}
          <div className="w-full bg-gray-200 rounded-full h-3 mb-4">
            <div 
              className={`h-3 rounded-full transition-all duration-500 ${getScoreBgColor(overallScore)}`}
              style={{ width: `${Math.min(overallScore, 100)}%` }}
            ></div>
          </div>
          
          <div className="text-sm text-gray-600">
            {overallScore >= 80 ? 'Excellent! Your resume is well-optimized for ATS systems.' :
             overallScore >= 60 ? 'Good! Your resume needs some improvements for better ATS performance.' :
             'Your resume needs significant improvements to pass ATS screening.'}
          </div>
        </div>
      </div>

      {/* Category Breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {categories.map((category, index) => (
          <div key={index} className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center">
                <div className={`w-4 h-4 ${getCategoryColor(category.color)} rounded-full mr-3`}></div>
                <h3 className="text-lg font-semibold text-gray-900">{category.name}</h3>
              </div>
              <div className={`text-2xl font-bold ${getScoreColor(category.score)}`}>
                {category.score}%
              </div>
            </div>
            
            {/* Category Progress Bar */}
            <div className="w-full bg-gray-200 rounded-full h-2 mb-4">
              <div 
                className={`h-2 rounded-full transition-all duration-500 ${getScoreBgColor(category.score)}`}
                style={{ width: `${Math.min(category.score, 100)}%` }}
              ></div>
            </div>
            
            {/* Checks */}
            <div className="space-y-4">
              {category.checks.map((check) => (
                <div key={check.id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-start space-x-3">
                    {getStatusIcon(check.status)}
                    <div className="flex-1">
                      <div className="flex items-center justify-between mb-2">
                        <h4 className={`font-medium ${getStatusColor(check.status)}`}>
                          {check.name}
                        </h4>
                        <span className={`px-2 py-1 rounded text-xs font-medium ${
                          check.impact === 'High' ? 'bg-red-100 text-red-800' :
                          check.impact === 'Medium' ? 'bg-yellow-100 text-yellow-800' :
                          'bg-green-100 text-green-800'
                        }`}>
                          {check.impact} Impact
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 mb-2">{check.description}</p>
                      <div className="bg-blue-50 p-3 rounded">
                        <p className="text-sm text-blue-800">
                          <span className="font-medium">💡 Tip:</span> {check.tip}
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Priority Actions */}
      {atsData.priority_actions && atsData.priority_actions.length > 0 && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <svg className="w-5 h-5 text-red-600 mr-2" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
            </svg>
            Priority Actions
          </h3>
          <div className="space-y-3">
            {atsData.priority_actions.map((action: string, index: number) => (
              <div key={index} className="flex items-start space-x-3">
                <div className="w-6 h-6 bg-red-100 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
                  <span className="text-red-600 font-bold text-sm">{index + 1}</span>
                </div>
                <p className="text-gray-700">{action}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Missing Skills */}
      {atsData.missing_skills && atsData.missing_skills.length > 0 && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <svg className="w-5 h-5 text-orange-600 mr-2" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
            </svg>
            Missing Skills ({atsData.missing_skills.length})
          </h3>
          <div className="flex flex-wrap gap-2">
            {atsData.missing_skills.map((skill: string, index: number) => (
              <span key={index} className="px-3 py-1 bg-orange-100 text-orange-800 rounded-full text-sm">
                {skill}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default JobscanATSReport; 